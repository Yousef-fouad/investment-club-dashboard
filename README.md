# Your project's name

## The Plan

The Investment Club Research Dashboard is designed for student investors and investment club members who want to understand the financial performance of publicly traded companies. I plan to ask a friend interested in stock investing who is not enrolled in this course to test the product.

Users will select a company and a financial reporting period or enter a question in natural language. The dashboard will display historical annual revenue, net income and net profit margins through interactive charts and tables.

The company_financials table will contain real financial data collected from the SEC EDGAR Company Facts API using Python.

Data source: https://www.sec.gov/search-filings/edgar-application-programming-interfaces

The product will build on my existing Investment Club database. The assets and company_financials tables will be connected through the asset identifier, allowing SQL queries to retrieve financial information for the selected company.

The AI step will interpret a user's natural language question and extract the relevant company, financial metric and reporting period. These values will be used as parameters in the SQL query, allowing users to explore financial data without knowing SQL or Python.

## How to use it

1. Open this folder in a terminal.
2. `uv sync`
3. `uv run python db/build.py`
4. For AI questions, set `OPENROUTER_API_KEY` in your local, Git-ignored `.env` file.
5. `uv run marimo run dashboard.py`

## Data provenance

The original investment club data is generated demonstration data, including
members, portfolios, trades and closing prices. It is not actual market data.

The 30 company financial records use SEC Company Facts sources linked in
`db/data/company_financials.csv`. That dataset was committed on 2026-12-03;
the original download date was not recorded and has not been independently
established by this audit. No new financial data was downloaded during the audit.

## Audit checks

Run `uv run python audit_checks.py` for local checks without AI credits.
Add `--live` to make two OpenRouter requests using the configured key.
