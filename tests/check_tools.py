"""Checks that the skills and the README name only what the live server has.

WHY: a skill that names a removed tool fails with no warning until a user
runs it. The server's tool list changes on its own schedule, so the only
reliable reference is the live list.

WHEN: before each release, and after each change to the server's tools.

HOW: `tools/list` answers without an account, so the script sends a made-up
key and never requests data. Every `code` word in the documents must be a
tool, an input or an input value of the server, a skill of this plugin, or
a name in RESPONSE_FIELDS. A dataset must also belong to the tool named just
before it.
"""

import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SERVER_URL = "https://mcp.financialdatasets.ai/api"

# Names that tool answers contain. The tool list does not describe answers,
# so these are kept by hand, from https://financialdatasets.ai/openapi.json.
RESPONSE_FIELDS = {
    "filing_url", "source_url", "citation.link", "citation.section", "title", "date",
    "estimated_revenue", "revenue_surprise_pct", "estimated_earnings_per_share", "eps_surprise_pct",
    "change_direction", "no_documents",
}
# Names of this plugin and of Antigravity that a document may also use.
OTHER_NAMES = {"financial-datasets", "plugin.json", "version", "tests/", "check_tools.py", "/mcp"}

CODE_WORD = re.compile(r"`([^`\n]+)`")
TOOL_WITH_DATASET = re.compile(r"`(\w+)` with dataset ((?:`\w+`(?:, | or | and )?)+)")
FENCED_BLOCK = re.compile(r"^```.*?^```", re.MULTILINE | re.DOTALL)


def post(message: dict, session_id: str | None = None) -> tuple[dict | None, str | None]:
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "User-Agent": "fd-plugin-check/1.0",
        "X-API-KEY": "not-a-real-key",
        **({"Mcp-Session-Id": session_id} if session_id else {}),
    }
    request = urllib.request.Request(SERVER_URL, json.dumps(message).encode(), headers)

    with urllib.request.urlopen(request, timeout=30) as response:
        lines = response.read().decode().splitlines()
        payloads = [line.removeprefix("data:") for line in lines if line.startswith(("data:", "{"))]
        return (json.loads(payloads[-1]) if payloads else None), response.headers.get("Mcp-Session-Id")


def fetch_tools() -> dict[str, dict]:
    """Returns the inputs of each live tool, by tool name."""
    client = {"name": "fd-plugin-check", "version": "1.0"}
    params = {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": client}
    _, session_id = post({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": params})
    post({"jsonrpc": "2.0", "method": "notifications/initialized"}, session_id)
    answer, _ = post({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}, session_id)
    return {tool["name"]: tool["inputSchema"].get("properties", {}) for tool in answer["result"]["tools"]}


def get_values(schema: dict) -> set[str]:
    return set(schema.get("enum", [])) | set(schema.get("items", {}).get("enum", []))


def get_known_names(tools: dict[str, dict]) -> set[str]:
    inputs = [(name, schema) for properties in tools.values() for name, schema in properties.items()]
    values = set().union(*(get_values(schema) for _, schema in inputs))
    skills = {folder.name for folder in (ROOT / "skills").iterdir() if folder.is_dir()}
    markets = {"UK", "FR", "JP"}  # `market` is free text in the tool list
    return (
        set(tools) | {name for name, _ in inputs} | values | markets
        | skills | {f"/{skill}" for skill in skills} | RESPONSE_FIELDS | OTHER_NAMES
    )


def is_literal(word: str) -> bool:
    """Is this an example of a value or an address, not a name to check?"""
    return word.isdigit() or word.startswith(("{", "https://"))


def find_problems(text: str, tools: dict[str, dict]) -> list[str]:
    prose = FENCED_BLOCK.sub("", text)
    known = get_known_names(tools)
    unknown = [
        f"the server has no `{word}`"
        for word in dict.fromkeys(CODE_WORD.findall(prose))
        if word not in known and not is_literal(word)
    ]
    misplaced = [
        f"`{tool}` has no dataset `{dataset}`"
        for tool, datasets in TOOL_WITH_DATASET.findall(prose)
        for dataset in CODE_WORD.findall(datasets)
        if dataset not in tools.get(tool, {})  # an input that follows the dataset, such as `period`
        and dataset not in get_values(tools.get(tool, {}).get("dataset", {}))
    ]
    return unknown + misplaced


def main() -> int:
    tools = fetch_tools()
    documents = [ROOT / "README.md", *sorted((ROOT / "skills").glob("*/SKILL.md"))]
    problems = [
        f"{document.relative_to(ROOT)}: {problem}"
        for document in documents
        for problem in find_problems(document.read_text(), tools)
    ]
    readme = documents[0].read_text()
    problems += [f"README.md: the tool `{tool}` is not in the table" for tool in tools if f"| `{tool}` |" not in readme]

    print("\n".join(problems) or f"OK: {len(documents)} documents match the {len(tools)} live tools.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
