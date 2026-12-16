# Investment Club Research Dashboard

[Public Render dashboard](https://investment-club-dashboard.onrender.com/) · [GitHub repository](https://github.com/Yousef-fouad/investment-club-dashboard)

## The Plan

The Investment Club Research Dashboard is designed for student investors and investment club members who want to understand the financial performance of publicly traded companies. I plan to ask a friend interested in stock investing who is not enrolled in this course to test the product.

Users will select a company and a financial reporting period or enter a question in natural language. The dashboard will display historical annual revenue, net income and net profit margins through interactive charts and tables.

The company_financials table will contain real financial data collected from the SEC EDGAR Company Facts API using Python.

Data source: https://www.sec.gov/search-filings/edgar-application-programming-interfaces

The product will build on my existing Investment Club database. The assets and company_financials tables will be connected through the asset identifier, allowing SQL queries to retrieve financial information for the selected company.

The AI step will interpret a user's natural language question and extract the relevant company, financial metric and reporting period. These values will be used as parameters in the SQL query, allowing users to explore financial data without knowing SQL or Python.

## How to use it

Open the public dashboard, select a company, fiscal-year range and metric, or submit a question with **Ask AI**. Supported companies: Apple, Microsoft, Alphabet, Amazon and NVIDIA. Historical fiscal years: 2020–2025. This educational research product provides historical results, not forecasts or investment advice. The free Render service may take time to start after inactivity.

**Product:** [Open the live dashboard on Render](https://investment-club-dashboard.onrender.com/)

**Walkthrough video:** [Watch the recording (Google Drive)](https://drive.google.com/file/d/1mZzlc7LFaN6D1d2ka-8J34YsTxUyl7tA/view?usp=sharing)

Run locally from this repository's root:

```powershell
uv sync --frozen
uv run python db/build.py
uv run marimo run dashboard.py
```

Set `OPENROUTER_API_KEY` in the local, Git-ignored `.env` file; on Render use environment settings. Never commit the key. The required configuration remains OpenRouter, the `anthropic` SDK, model `deepseek/deepseek-v4.1-flash-1017`, base URL `https://openrouter.ai/api`, disabled thinking and 300 maximum output tokens.

Run checks without AI credits:

```powershell
uv run marimo check dashboard.py
uv run python audit_checks.py
uv run python feedback_checks.py
uv run python dashboard.py
```

Adding `--live` to the audit command makes two paid API requests. See [testing_report.md](testing_report.md) for actual results and limitations. [pyproject.toml](pyproject.toml) and [uv.lock](uv.lock) record dependencies; the generated DuckDB file is ignored by Git.

## The person who tried it

**Independent external tester:** Sheikh Sabah Al Sabah

**Position:** Assistant Director of the Financial Affairs Department, Amiri Diwan of Kuwait.

**Education and qualification:** Studied Finance at Gulf University for Science and Technology (GUST), Kuwait, and passed Level II of the CFA Programme.

Sabah was selected as an independent tester because his finance background was relevant to reviewing the dashboard's financial presentation, functionality and usability. He tested the deployed dashboard, explored historical financial charts, changed the selected company and reviewed the displayed financial results. His feedback focused on making the information easier to interpret and the website easier to use. A question he raised concerned whether clearer colours and interactive hover details would improve chart readability (paraphrased, not a verbatim quote).

| Sabah's feedback | Improvement implemented |
| --- | --- |
| More engaging colours and visual distinction | Blue revenue, teal net income and purple margin charts, with matching KPI accents; selected comparison company green and peers grey. |
| More informative chart interactions | Tooltips with company, fiscal year, metric and formatted values; larger hovered points and outlined hovered bars. |
| Better synchronisation of filters and tables | Shared company/year/metric context across tables, plus an updating message while dependent output refreshes. |
| More responsive layout | Filters stack below 700 pixels; year controls remain visible; wide tables scroll within containers. |
| Clearer guidance for unsupported AI questions | Responses explain supported companies and years, and clarify that forecasts are unavailable. |

**Separate in-class test:** Antonio, an OIM6301 classmate, tested the dashboard in class with the professor's approval. His feedback emphasized visual design, interactivity and ease of navigation, which also informed the interface improvements. Antonio's observations and Sabah's external review are recorded separately in [feedback.md](feedback.md).

Financial calculations, SQL and independent verification are preserved. Developer tests are separate from tester feedback; no external retest is claimed.

## How I know these numbers are right

[The SEC financial CSV](db/data/company_financials.csv) contains 30 records: five companies × six years, 2020–2025. Records include reporting periods, USD revenue and income, XBRL tags, filing dates, accession numbers and Company Facts source addresses. [The collector](db/fetch_financials.py) defines extraction rules; [the builder](db/build.py) recreates the database and validates constraints and counts.

Source: [SEC EDGAR Company Facts API documentation](https://www.sec.gov/search-filings/edgar-application-programming-interfaces). The dataset was committed on 2026-12-03. The original download date was not recorded; the commit date is not a verified download date. No financial data was replaced during these checks. This audit did not independently authenticate historical figures against the original filings.

The original members, portfolios, trades and closing prices are generated demonstration data, not actual member records or market observations.

Expected database: 15 members, 18 portfolios, 12 assets, 13 ticker-history records, 3,340 closing prices, 344 trades and 30 financial records, plus `portfolio_holdings` and `financial_overview` views. The financial join retains 30 rows before and after, without duplicate or missing company-year combinations.

[Independent Python verification — Cell 17](https://github.com/Yousef-fouad/investment-club-dashboard/blob/main/dashboard.py#L679) reads the CSV directly, loops over selected years, computes net income / revenue × 100, and compares each result with SQL using a tolerance of 0.000001 percentage points. PASS also requires matching year coverage and row counts.

For example, Apple's 2025 revenue is $416.161 billion and net income is $112.010 billion, giving approximately 26.92% margin. Agreement checks the calculations against the stored CSV; it does not independently verify the filings.

## Your SQL join and your AI step

### SQL join

[Cell 6](https://github.com/Yousef-fouad/investment-club-dashboard/blob/main/dashboard.py#L227) joins `company_financials` to `assets` on `asset_id`, then adds `ticker_history` on the same ID with `end_date IS NULL`. Financial figures come from the first table, company names/sectors from the second and current ticker symbols from the third. Current tickers label historical periods.

The asset ID and year endpoints are supplied separately to three `?` placeholders. SQL filters the requested rows and calculates margin. Only the small result is loaded into the page. The full join has 30 rows before and after; one company returns at most six annual rows.

### AI step

[Interpretation and validation](https://github.com/Yousef-fouad/investment-club-dashboard/blob/main/ai_assistant.py#L126) accepts exactly four fields for success: ticker, metric, start year and end year. Python checks JSON, fields, types, allowed companies/metrics and year bounds. A separate, explicitly defined rejection response may identify an unsupported company; it never becomes query input.

[The request function](https://github.com/Yousef-fouad/investment-club-dashboard/blob/main/ai_assistant.py#L201) uses python-dotenv and the environment key, rejects explicit out-of-range years locally, and calls the required model for language interpretation. It requests neither executable SQL nor financial figures.

[Cell 14](https://github.com/Yousef-fouad/investment-club-dashboard/blob/main/dashboard.py#L555) handles parameters or a user-facing error. [Cell 15](https://github.com/Yousef-fouad/investment-club-dashboard/blob/main/dashboard.py#L575) passes validated asset ID and years to fixed SQL with `?` placeholders. The metric selects an allowed database result field. All financial answers come from DuckDB.

## The verification question

An early AI-generated version placed `app.run()` before the assistant cells. Marimo parsed only 11 cells and omitted the AI interface. The premature guard was removed, leaving one final guard after every cell. The correction was checked through notebook parsing, execution, Marimo validation and browser submissions.

The integration correction is in [commit 56606d3](https://github.com/Yousef-fouad/investment-club-dashboard/commit/56606d3). [audit_checks.py](https://github.com/Yousef-fouad/investment-club-dashboard/blob/main/audit_checks.py) checks the initial interface, mocked AI through actual DuckDB queries, invalid replies, required API settings and filter changes. [feedback_checks.py](https://github.com/Yousef-fouad/investment-club-dashboard/blob/main/feedback_checks.py) checks repeated filter states, table contexts, rankings, independent verification and rejection messages.

Later browser checks caught temporary new-heading/old-row mismatches during reactive refreshes. Tables now carry selection context, and stale/loading output is hidden behind an updating message. This is why generated code needs runtime and browser checks as well as syntax validation.

## Going Further

[Cross-company benchmarking — Cell 18](https://github.com/Yousef-fouad/investment-club-dashboard/blob/main/dashboard.py#L800) compares five companies for the last selected year, ranks them by the selected metric, and shows the selected company's value/rank and the unweighted five-company average.

Green selection, grey peers, hover outlines and detailed tooltips support comparison. Companies have different business models and fiscal year-end dates, so this selected group is not necessarily a direct industry peer group. These features and the external-feedback improvements extend the original historical analysis without changing its data or calculations.



