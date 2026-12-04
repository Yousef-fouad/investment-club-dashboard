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
3. `uv run marimo run <your-notebook>.py`, with the path to your notebook in place of `<your-notebook>.py`, angle brackets included.
