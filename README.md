# Financial Datasets

The official [Financial Datasets](https://www.financialdatasets.ai) plugin for Google Antigravity. Ask about a public company and get an answer built from its financial statements, SEC filings, KPIs, ownership and prices, with links to the source filings.

## Set up

1. Install the plugin.
2. On the first question, Antigravity opens a browser window. Sign in to Financial Datasets, or create an account, and approve access.
3. Ask a question.

There is no API key to paste. Usage is billed to the Financial Datasets account you sign in with, at the same rates as the API. See [pricing](https://www.financialdatasets.ai/pricing).

To install from this repository with the Antigravity CLI:

```bash
agy plugin install https://github.com/financial-datasets/antigravity-plugin
```

## Try it

- "Review NVIDIA's latest earnings against its guidance and link each filing"
- "Why did Nike's gross margin change last quarter? Quote the filing"
- "Which companies announced a new CFO in the last 30 days?"
- "Give me a snapshot of Costco"
- "Are insiders at Palantir selling, and is it under a trading plan?"
- "Find software companies with revenue above $1 billion and a P/E ratio under 20"

## Skills

| Skill | What it does |
| --- | --- |
| `/earnings-review` | Results against estimates and the company's own guidance, with the reasons from the press release and filings |
| `/company-snapshot` | One page on a company: business, valuation, recent quarters, main risks and news |
| `/read-filing` | Finds and quotes what a company said in a 10-K, 10-Q, 8-K or proxy statement |
| `/ownership-check` | Insiders, institutions, stakes above 5%, US House members and ETF holdings |
| `/find-companies` | Companies that match numbers, or that said or announced something |

## Tools

| Tool | Data |
| --- | --- |
| `search` | Passages from 10-K, 10-Q, 8-K and proxy filings, word for word, with links |
| `get_financials` | Income statements, balance sheets, cash flow statements, segments and details from the notes, such as debt, leases and taxes |
| `get_metrics` | Financial metrics, company KPIs, guidance and non-GAAP measures |
| `get_earnings` | Reported results with estimates |
| `get_filings` | Lists of SEC filings and the text of their sections |
| `get_stock_prices` | Latest and historical prices |
| `get_company_facts` | Company name, sector, industry, exchange and status |
| `get_insider_trades` | Insider trades, sale notices, trading plans and holdings |
| `get_institutional_ownership` | 13F holdings and 13D and 13G stakes |
| `get_politician_trades` | Trades disclosed by members of the US House |
| `get_index_fund` | ETF and index fund holdings |
| `screen_stocks` | Companies that match financial filters |
| `get_macro_data` | Treasury yields, policy rates, inflation, labor, GDP and GPU prices |
| `get_news` | Company and market news |
| `get_balance` | The balance of your Financial Datasets account |
| `submit_feedback` | Sends a note about the data or the tools to Financial Datasets |

Coverage is US public companies, with financial statements and metrics for UK, French and Japanese companies too. There are no earnings call transcripts. Full reference: [docs.financialdatasets.ai/mcp-server](https://docs.financialdatasets.ai/mcp-server).

## What the plugin sends and does

- It makes one connection, to `https://mcp.financialdatasets.ai`, and signs you in with OAuth. It stores no key and no secret.
- Each tool call sends the inputs of that call, such as a ticker or a search query, to Financial Datasets.
- Every tool only reads data, except `submit_feedback`, which sends the note you ask for.
- No tool places a trade or moves money.
- The plugin is Markdown and JSON. It has no hooks and runs no code on your computer. The script in `tests/` is for maintainers of this repository.

[Privacy policy](https://www.financialdatasets.ai/privacy-policy) and [terms of use](https://www.financialdatasets.ai/terms-of-use).

## Not investment advice

The plugin reports and explains what companies filed. It does not rate stocks, set price targets or recommend a trade. Check the linked source before you rely on a number.

## Problems

| Problem | What to do |
| --- | --- |
| The browser sign-in does not open | Open the plugin under **Plugins > Installed** and sign in there, or run `/mcp` in the CLI and select **Authenticate** |
| A tool says that sign-in is required | Sign out of the plugin, then sign in again |
| A tool says that the balance is empty | Follow the payment link in the message, or see [pricing](https://www.financialdatasets.ai/pricing) |

Email [support@financialdatasets.ai](mailto:support@financialdatasets.ai) for help.

## For maintainers

Run both checks before each release, then raise `version` in `plugin.json`:

```bash
python3 tests/check_tools.py
agy plugin validate --strict .
```

`check_tools.py` reads the tool list of the live server and fails when a skill or this README names a tool, a dataset or an input that the server does not have. It needs no account.

## License

MIT
