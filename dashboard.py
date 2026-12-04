
import marimo

app = marimo.App(width="full")


# CELL 1: Import libraries
@app.cell
def _():
    import marimo as mo
    import duckdb
    import altair as alt
    import polars as pl
    from pathlib import Path

    return mo, duckdb, alt, pl, Path


# CELL 2: Database connection
@app.cell
def _(mo, Path, duckdb):
    database = (
        Path(mo.notebook_dir())
        / "db"
        / "database.duckdb"
    )

    def query_database(sql, parameters=None):
        with duckdb.connect(
            str(database), read_only=True
        ) as con:
            return con.execute(
                sql, parameters or []
            ).pl()

    return database, query_database


# CELL 3: Dashboard heading
@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    # Investment Club Research Dashboard

    **Financial intelligence for student investors**

    Explore the financial performance of leading
    publicly traded companies using real annual
    financial data from SEC filings.

    ---
    """)
    return


# CELL 4: Retrieve available companies
@app.cell
def _(query_database):
    companies = query_database("""
        SELECT DISTINCT
            a.asset_id,
            a.name AS company,
            t.ticker
        FROM assets AS a
        INNER JOIN company_financials AS f
            ON a.asset_id = f.asset_id
        INNER JOIN ticker_history AS t
            ON a.asset_id = t.asset_id
            AND t.end_date IS NULL
        ORDER BY company
    """)

    company_options = {
        f"{row['company']} ({row['ticker']})":
            row["asset_id"]
        for row in companies.to_dicts()
    }

    return companies, company_options


# CELL 5: Interactive filters
@app.cell(hide_code=True)
def _(mo, company_options):
    company_filter = mo.ui.dropdown(
        options=company_options,
        value="Apple (AAPL)",
        label="Select company",
        full_width=True,
    )

    year_filter = mo.ui.range_slider(
        start=2020,
        stop=2025,
        step=1,
        value=[2020, 2025],
        label="Fiscal year range",
        full_width=True,
    )

    metric_filter = mo.ui.dropdown(
        options=[
            "Revenue",
            "Net Income",
            "Net Profit Margin",
        ],
        value="Revenue",
        label="Financial metric",
        full_width=True,
    )

    mo.vstack([
        mo.md("## Research filters"),
        mo.hstack([
            company_filter,
            year_filter,
            metric_filter,
        ], widths=[1, 1.5, 1]),
        mo.md("---"),
    ])

    return company_filter, year_filter, metric_filter


# CELL 6: Parameterised SQL join
@app.cell
def _(
    query_database,
    company_filter,
    year_filter,
):
    financial_sql = """
        SELECT
            a.asset_id,
            a.name AS company,
            t.ticker,
            a.sector,
            f.fiscal_year,
            f.period_end,
            f.revenue,
            f.net_income,
            f.net_income * 100.0
                / f.revenue AS net_profit_margin,
            f.currency,
            f.source_url
        FROM company_financials AS f
        INNER JOIN assets AS a
            ON f.asset_id = a.asset_id
        INNER JOIN ticker_history AS t
            ON a.asset_id = t.asset_id
            AND t.end_date IS NULL
        WHERE a.asset_id = ?
            AND f.fiscal_year BETWEEN ? AND ?
        ORDER BY f.fiscal_year
    """

    financial_data = query_database(
        financial_sql,
        [
            company_filter.value,
            year_filter.value[0],
            year_filter.value[1],
        ],
    )

    return financial_sql, financial_data


# CELL 7: Financial overview
@app.cell(hide_code=True)
def _(mo, financial_data):
    mo.stop(
        financial_data.is_empty(),
        mo.md("No financial records found."),
    )

    latest = financial_data.row(
        -1, named=True
    )

    company_name = latest["company"]
    company_ticker = latest["ticker"]
    latest_year = latest["fiscal_year"]

    mo.md(f"""
    ## {company_name} ({company_ticker})

    **Sector:** {latest["sector"]}

    Financial overview for fiscal year
    **{latest_year}** — latest year in your selection.
    """)

    return latest, company_name, company_ticker, latest_year


# CELL 8: Key performance indicators
@app.cell(hide_code=True)
def _(mo, latest):
    revenue_card = mo.stat(
        label="Annual Revenue",
        value=f"${latest['revenue'] / 1e9:,.2f}B",
        bordered=True,
    )

    income_card = mo.stat(
        label="Net Income",
        value=f"${latest['net_income'] / 1e9:,.2f}B",
        bordered=True,
    )

    margin_card = mo.stat(
        label="Net Profit Margin",
        value=f"{latest['net_profit_margin']:.2f}%",
        bordered=True,
    )

    mo.hstack([
        revenue_card,
        income_card,
        margin_card,
    ], widths="equal")

    return


# CELL 9: Historical financial chart
@app.cell(hide_code=True)
def _(
    mo,
    alt,
    financial_data,
    metric_filter,
    company_name,
):
    metric_settings = {
        "Revenue": ("revenue", "USD billions", 1e9),
        "Net Income": (
            "net_income", "USD billions", 1e9
        ),
        "Net Profit Margin": (
            "net_profit_margin", "Percentage (%)", 1
        ),
    }

    metric_column, axis_title, divisor = (
        metric_settings[metric_filter.value]
    )

    chart_rows = [
        {
            "Fiscal Year": str(row["fiscal_year"]),
            "Value": row[metric_column] / divisor,
        }
        for row in financial_data.to_dicts()
    ]

    chart_base = alt.Chart(
        alt.Data(values=chart_rows)
    ).encode(
        x=alt.X(
            "Fiscal Year:O",
            title="Fiscal Year",
            sort="ascending",
        ),
        y=alt.Y(
            "Value:Q",
            title=axis_title,
        ),
        tooltip=[
            alt.Tooltip("Fiscal Year:O"),
            alt.Tooltip(
                "Value:Q",
                title=metric_filter.value,
                format=",.2f",
            ),
        ],
    )

    chart = (
        chart_base.mark_line(
            color="#16a34a",
            strokeWidth=3,
            point=True,
        )
        .properties(
            title=(
                f"{company_name} — "
                f"{metric_filter.value}"
            ),
            height=350,
            width="container",
        )
    )

    mo.vstack([
        mo.md("## Historical performance"),
        mo.ui.altair_chart(chart),
    ])

    return


# CELL 10: Financial data table
@app.cell(hide_code=True)
def _(mo, pl, financial_data):
    display_table = financial_data.select([
        pl.col("fiscal_year").alias("Fiscal Year"),
        (
            pl.col("revenue") / 1e9
        ).round(3).alias("Revenue ($B)"),
        (
            pl.col("net_income") / 1e9
        ).round(3).alias("Net Income ($B)"),
        pl.col("net_profit_margin")
        .round(2)
        .alias("Net Profit Margin (%)"),
    ])

    mo.vstack([
        mo.md("## Annual financial statements"),
        mo.ui.table(display_table),
    ])

    return display_table,


# CELL 11: Data source and methodology
@app.cell(hide_code=True)
def _(mo, latest):
    source_url = latest["source_url"]

    mo.md(f"""
    ---

    ### Data source and methodology

    Financial data is collected from annual
    SEC Form 10-K disclosures through the
    SEC EDGAR Company Facts API.

    [View company source data]({source_url})

    [SEC EDGAR API documentation](
    https://www.sec.gov/search-filings/edgar-application-programming-interfaces)

    Revenue and net income are reported in US dollars.

    **Net profit margin = Net income / Revenue × 100**

    Fiscal years refer to the calendar year in
    which each company's annual reporting period ends.
    Companies may have different fiscal year-end dates.

    This dashboard is intended for educational
    financial research, not investment advice.
    """)

    return


if __name__ == "__main__":
    app.run()
