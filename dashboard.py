
import marimo

__generated_with = "0.24.2"
app = marimo.App(width="full")

# CELL 1: Import libraries
@app.cell
def _():
    import marimo as mo
    import duckdb
    import altair as alt
    import polars as pl
    from pathlib import Path

    dashboard_palette = {
        "Revenue": "#2563eb",
        "Net Income": "#0f766e",
        "Net Profit Margin": "#7c3aed",
        "selected": "#16a34a",
        "peer": "#64748b",
        "text": "#334155",
        "grid": "#e2e8f0",
    }

    return mo, duckdb, alt, pl, Path, dashboard_palette


# Responsive layout and loading states
@app.cell(hide_code=True)
def _(mo):
    mo.Html("""
    <style>
    .marimo-cell, .output-area, .output { min-width: 0; max-width: 100%; }
    [style*="--research-filters"] > div {
        display: grid !important;
        grid-template-columns: minmax(0, 1fr) minmax(0, 1.5fr) minmax(0, 1fr);
    }
    [style*="--research-filters"] > div > div { min-width: 0; }
    marimo-table { display: block; min-width: 0; max-width: 100%; overflow-x: auto; }
    .marimo-output-stale:not(:has([style*="--research-filters"])),
    .marimo-output-loading:not(:has([style*="--research-filters"])) {
        position: relative; min-height: 3rem;
    }
    .marimo-output-stale:not(:has([style*="--research-filters"])) > *,
    .marimo-output-loading:not(:has([style*="--research-filters"])) > * {
        visibility: hidden; pointer-events: none;
    }
    .marimo-output-stale:not(:has([style*="--research-filters"]))::before,
    .marimo-output-loading:not(:has([style*="--research-filters"]))::before {
        content: "Updating results…"; position: absolute; top: 0.5rem;
    }
    @media (max-width: 700px) {
        [style*="--research-filters"] > div { grid-template-columns: minmax(0, 1fr); }
        .marimo-cell .output > div { min-width: 0; }
        marimo-stat { min-width: 0; overflow-wrap: anywhere; }
    }
    </style>
    """)
    return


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

    return company_filter, year_filter, metric_filter


# Filter layout and current selection context
@app.cell(hide_code=True)
def _(mo, company_filter, year_filter, metric_filter, company_options):
    _company_label = ""
    for _label, _asset_id in company_options.items():
        if _asset_id == company_filter.value:
            _company_label = _label
    selection_context = (
        f"{_company_label} | FY {year_filter.value[0]}–{year_filter.value[1]}"
        f" | {metric_filter.value}"
    )

    mo.vstack([
        mo.md("## Research filters"),
        mo.hstack([
            company_filter,
            mo.vstack([
                year_filter,
                mo.md(
                    f"**Start:** {year_filter.value[0]} · "
                    f"**End:** {year_filter.value[1]}"
                ),
            ]),
            metric_filter,
        ], widths=[1, 1.5, 1]).style({"--research-filters": "1"}),
        mo.md("---"),
    ])

    return selection_context,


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
def _(mo, latest, dashboard_palette):
    revenue_card = mo.stat(
        label="Annual Revenue",
        value=f"${latest['revenue'] / 1e9:,.2f}B",
        bordered=True,
    ).style({"border-top": f"4px solid {dashboard_palette['Revenue']}"})

    income_card = mo.stat(
        label="Net Income",
        value=f"${latest['net_income'] / 1e9:,.2f}B",
        bordered=True,
    ).style({"border-top": f"4px solid {dashboard_palette['Net Income']}"})

    margin_card = mo.stat(
        label="Net Profit Margin",
        value=f"{latest['net_profit_margin']:.2f}%",
        bordered=True,
    ).style({"border-top": f"4px solid {dashboard_palette['Net Profit Margin']}"})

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
    dashboard_palette,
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

    chart_rows = []
    for row in financial_data.to_dicts():
        _value = row[metric_column] / divisor
        if metric_filter.value == "Net Profit Margin":
            _formatted_value = f"{_value:,.2f}%"
        else:
            _formatted_value = f"${_value:,.3f} billion"
        chart_rows.append({
            "Company": row["company"],
            "Fiscal Year": str(row["fiscal_year"]),
            "Metric": metric_filter.value,
            "Value": _value,
            "Formatted Value": _formatted_value,
        })

    _history_hover = alt.selection_point(
        name="history_hover",
        fields=["Fiscal Year"],
        nearest=True,
        on="pointerover",
        clear="pointerout",
        empty=False,
    )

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
            alt.Tooltip("Company:N"),
            alt.Tooltip("Fiscal Year:O"),
            alt.Tooltip("Metric:N"),
            alt.Tooltip("Formatted Value:N", title="Value"),
        ],
    )

    chart = (
        (chart_base.mark_line(
            color=dashboard_palette[metric_filter.value],
            strokeWidth=3,
        ) + chart_base.mark_circle(
            color=dashboard_palette[metric_filter.value],
            stroke="white",
            strokeWidth=2,
        ).encode(
            size=alt.condition(_history_hover, alt.value(180), alt.value(70)),
            opacity=alt.value(1),
        ).add_params(_history_hover))
        .properties(
            title=(
                f"{company_name} — "
                f"{metric_filter.value}"
            ),
            height=350,
            width="container",
        )
        .configure_axis(
            labelColor=dashboard_palette["text"],
            titleColor=dashboard_palette["text"],
            gridColor=dashboard_palette["grid"],
        )
        .configure_view(stroke=None)
    )

    mo.vstack([
        mo.md("## Historical performance"),
        mo.ui.altair_chart(
            chart, chart_selection=False, legend_selection=False,
        ),
    ])

    return


# CELL 10: Financial data table
@app.cell(hide_code=True)
def _(mo, pl, financial_data, selection_context):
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
        mo.ui.table(display_table, label=selection_context).style(
            {"min-width": "0", "max-width": "100%", "overflow-x": "auto"}
        ),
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

    The original investment club members, portfolios,
    trades and closing prices are generated demonstration
    data, not actual member records or market observations.
    Only the company financial statements use SEC data.
    """)

    return


# CELL 12: AI assistant imports
@app.cell
def _():
    from ai_assistant import (
        interpret_question,
        format_value,
        METRICS,
    )

    return interpret_question, format_value, METRICS


# CELL 13: AI research interface
@app.cell(hide_code=True)
def _(mo):
    ai_question = mo.ui.text_area(
        placeholder="What was Apple's revenue in 2025?",
        label="Your financial question",
        max_length=500,
        full_width=True,
    ).form(
        submit_button_label="Ask AI",
        clear_on_submit=False,
    )

    mo.vstack([
        mo.md("""
        ---

        ## AI Research Assistant

        Explore company financial statements
        by asking questions in natural language.

        **Supported companies:** Apple, Microsoft,
        Alphabet, Amazon and NVIDIA.

        **Available fiscal years:** 2020–2025.

        **Available metrics:** Revenue, net income
        and net profit margin.

        Questions are processed through OpenRouter
        using DeepSeek. Do not enter personal or
        confidential information.
        """),
        ai_question,
    ])

    return ai_question,


# CELL 14: Interpret the user's question
@app.cell
def _(mo, ai_question, interpret_question):
    mo.stop(ai_question.value is None)

    ai_parameters = None
    ai_error = None

    try:
        ai_parameters = interpret_question(
            ai_question.value
        )

    except (ValueError, RuntimeError) as error:
        ai_error = str(error)

    return ai_parameters, ai_error


# CELL 15: Query the database
@app.cell
def _(mo, ai_parameters, ai_error, query_database):
    mo.stop(
        ai_error is not None,
        mo.callout(
            ai_error or "",
            kind="warn",
        ),
    )

    mo.stop(ai_parameters is None)

    ai_sql = """
        SELECT
            a.name AS company,
            t.ticker,
            f.fiscal_year,
            f.revenue,
            f.net_income,
            f.net_income * 100.0
                / f.revenue AS net_profit_margin,
            f.source_url
        FROM company_financials AS f
        INNER JOIN assets AS a
            ON f.asset_id = a.asset_id
        INNER JOIN ticker_history AS t
            ON a.asset_id = t.asset_id
            AND t.end_date IS NULL
        WHERE f.asset_id = ?
            AND f.fiscal_year BETWEEN ? AND ?
        ORDER BY f.fiscal_year
    """

    ai_results = query_database(
        ai_sql,
        [
            ai_parameters["asset_id"],
            ai_parameters["start_year"],
            ai_parameters["end_year"],
        ],
    )

    return ai_sql, ai_results


# CELL 16: Display the financial research result
@app.cell(hide_code=True)
def _(
    mo,
    ai_results,
    ai_parameters,
    format_value,
    METRICS,
):
    mo.stop(
        ai_results.is_empty(),
        mo.md("No matching financial records found."),
    )

    ai_metric = ai_parameters["metric"]
    ai_metric_label = METRICS[ai_metric]

    ai_rows = ai_results.to_dicts()

    ai_answer_lines = [
        (
            f"**{row['company']} — FY "
            f"{row['fiscal_year']}:** "
            f"{format_value(row[ai_metric], ai_metric)}"
        )
        for row in ai_rows
    ]

    mo.vstack([
        mo.md(f"### Research result: {ai_metric_label}"),
        mo.callout(
            mo.md("\n\n".join(ai_answer_lines)),
            kind="success",
        ),
        mo.md(
            f"**Interpreted company:** "
            f"{ai_parameters['ticker']}\n\n"
            f"**Financial metric:** "
            f"{ai_metric_label}\n\n"
            f"**Fiscal years:** "
            f"{ai_parameters['start_year']}–"
            f"{ai_parameters['end_year']}"
        ),
        mo.md(
            f"[View SEC source data]"
            f"({ai_rows[0]['source_url']})"
        ),
        mo.md("""
        The AI interprets your question.
        All financial figures are retrieved from
        the SEC financial database through
        parameterised SQL queries.
        """),
    ])

    return


# CELL 17: Independent Python and SQL verification
@app.cell
def _(mo, Path, financial_data, company_filter, year_filter, selection_context):
    import csv
    import math

    _csv_path = (
        Path(mo.notebook_dir())
        / "db"
        / "data"
        / "company_financials.csv"
    )

    _python_margins = {}

    with _csv_path.open(
        encoding="utf-8", newline=""
    ) as _file:

        for _row in csv.DictReader(_file):
            _asset_id = int(_row["asset_id"])
            _year = int(_row["fiscal_year"])

            if (
                _asset_id == company_filter.value
                and year_filter.value[0]
                <= _year
                <= year_filter.value[1]
            ):
                _revenue = int(_row["revenue"])
                _income = int(_row["net_income"])

                _python_margins[_year] = (
                    _income / _revenue * 100
                )

    _sql_margins = {
        _row["fiscal_year"]: _row["net_profit_margin"]
        for _row in financial_data.to_dicts()
    }

    verification_results = []

    for _year in sorted(
        _python_margins.keys() | _sql_margins.keys()
    ):
        _python_value = _python_margins.get(_year)
        _sql_value = _sql_margins.get(_year)

        _matches = (
            _python_value is not None
            and _sql_value is not None
            and math.isclose(
                _python_value,
                _sql_value,
                rel_tol=0,
                abs_tol=0.000001,
            )
        )

        verification_results.append({
            "Fiscal Year": str(_year),
            "Python Margin (%)": (
                round(_python_value, 6)
                if _python_value is not None
                else None
            ),
            "SQL Margin (%)": (
                round(_sql_value, 6)
                if _sql_value is not None
                else None
            ),
            "Status": "PASS" if _matches else "FAIL",
        })

    verification_passed = (
        len(verification_results) > 0
        and len(verification_results)
        == year_filter.value[1] - year_filter.value[0] + 1
        and financial_data.height == len(verification_results)
        and all(
            _row["Status"] == "PASS"
            for _row in verification_results
        )
    )

    mo.vstack([
        mo.md("""
        ---

        ## Financial Data Verification

        Net profit margins are independently
        recalculated in Python directly from
        the SEC CSV file and compared with
        the SQL query results.

        The check updates automatically when
        the selected company or fiscal years
        change.
        """),

        mo.callout(
            (
                "PASS: All selected annual margins "
                "agree between Python and SQL."
                if verification_passed
                else "FAIL: A discrepancy was detected."
            ),
            kind=(
                "success"
                if verification_passed
                else "danger"
            ),
        ),

        mo.ui.table(verification_results, label=selection_context).style(
            {"min-width": "0", "max-width": "100%", "overflow-x": "auto"}
        ),
    ])

    return verification_results, verification_passed

# CELL 18: Cross-company financial comparison
@app.cell(hide_code=True)
def _(
    mo,
    alt,
    query_database,
    company_filter,
    year_filter,
    metric_filter,
    dashboard_palette,
    selection_context,
):
    _comparison_year = year_filter.value[1]

    comparison_sql = """
        SELECT
            a.asset_id,
            a.name AS company,
            t.ticker,
            f.fiscal_year,
            f.revenue,
            f.net_income,
            f.net_income * 100.0
                / f.revenue AS net_profit_margin
        FROM company_financials AS f
        INNER JOIN assets AS a
            ON f.asset_id = a.asset_id
        INNER JOIN ticker_history AS t
            ON a.asset_id = t.asset_id
            AND t.end_date IS NULL
        WHERE f.fiscal_year = ?
        ORDER BY a.name
    """

    comparison_data = query_database(
        comparison_sql,
        [_comparison_year],
    )

    mo.stop(
        comparison_data.is_empty(),
        mo.md("No comparison data available."),
    )

    _metric_settings = {
        "Revenue": ("revenue", 1e9, "USD billions"),
        "Net Income": ("net_income", 1e9, "USD billions"),
        "Net Profit Margin": (
            "net_profit_margin", 1, "Percentage (%)"
        ),
    }

    _column, _divisor, _unit = (
        _metric_settings[metric_filter.value]
    )

    _rows = [
        {
            "Company": _row["company"],
            "Ticker": _row["ticker"],
            "Value": _row[_column] / _divisor,
            "Selected": (
                _row["asset_id"] == company_filter.value
            ),
        }
        for _row in comparison_data.to_dicts()
    ]

    for _row in _rows:
        _row["Fiscal Year"] = str(_comparison_year)
        _row["Metric"] = metric_filter.value
        if metric_filter.value == "Net Profit Margin":
            _row["Formatted Value"] = f"{_row['Value']:,.2f}%"
        else:
            _row["Formatted Value"] = f"${_row['Value']:,.3f} billion"

    _comparison_hover = alt.selection_point(
        name="comparison_hover",
        fields=["Company"],
        on="pointerover",
        clear="pointerout",
        empty=False,
    )

    _rows.sort(
        key=lambda row: row["Value"],
        reverse=True,
    )

    _average = sum(
        row["Value"] for row in _rows
    ) / len(_rows)

    _selected_rank = next(
        index
        for index, row in enumerate(_rows, start=1)
        if row["Selected"]
    )

    _selected = _rows[_selected_rank - 1]

    def _format(value):
        if metric_filter.value == "Net Profit Margin":
            return f"{value:,.2f}%"
        return f"${value:,.2f}B"

    _chart = (
        alt.Chart(alt.Data(values=_rows))
        .mark_bar(cornerRadiusEnd=5)
        .encode(
            x=alt.X("Value:Q", title=_unit),
            y=alt.Y(
                "Company:N",
                sort="-x",
                title=None,
            ),
            color=alt.Color(
                "Selected:N",
                scale=alt.Scale(
                    domain=[True, False],
                    range=[dashboard_palette["selected"], dashboard_palette["peer"]],
                ),
                legend=None,
            ),
            stroke=alt.condition(
                _comparison_hover,
                alt.value(dashboard_palette["text"]),
                alt.value("transparent"),
            ),
            strokeWidth=alt.condition(
                _comparison_hover, alt.value(2), alt.value(0),
            ),
            tooltip=[
                alt.Tooltip("Company:N"),
                alt.Tooltip("Ticker:N"),
                alt.Tooltip("Fiscal Year:N"),
                alt.Tooltip("Metric:N"),
                alt.Tooltip("Formatted Value:N", title="Value"),
            ],
        )
        .add_params(_comparison_hover)
        .properties(
            title=(
                f"{metric_filter.value} comparison "
                f"— FY {_comparison_year}"
            ),
            height=300,
            width="container",
        )
        .configure_axis(
            labelColor=dashboard_palette["text"],
            titleColor=dashboard_palette["text"],
            gridColor=dashboard_palette["grid"],
        )
        .configure_view(stroke=None)
    )

    _ranking_table = [
        {
            "Rank": index,
            "Company": row["Company"],
            "Ticker": row["Ticker"],
            f"{metric_filter.value} ({_unit})": (
                round(row["Value"], 3)
            ),
        }
        for index, row in enumerate(_rows, start=1)
    ]

    mo.vstack([
        mo.md(f"""
        ---

        ## Cross-Company Financial Comparison

        Compare the five supported companies using
        **{metric_filter.value}** for fiscal year
        **{_comparison_year}**.

        The selected company is highlighted in green.
        Change the research filters above to update
        this comparison.
        """),

        mo.hstack([
            mo.stat(
                label="Selected Company",
                value=_selected["Company"],
                bordered=True,
            ),
            mo.stat(
                label="Company Ranking",
                value=f"{_selected_rank} of {len(_rows)}",
                bordered=True,
            ),
            mo.stat(
                label="Selected Company Value",
                value=_format(_selected["Value"]),
                bordered=True,
            ),
            mo.stat(
                label="Five-Company Average",
                value=_format(_average),
                bordered=True,
            ),
        ], widths="equal"),

        mo.ui.altair_chart(
            _chart,
            chart_selection=False,
            legend_selection=False,
        ),

        mo.md("### Financial Rankings"),

        mo.ui.table(
            _ranking_table,
            label=f"{selection_context} | Benchmark FY {_comparison_year}",
        ).style({"min-width": "0", "max-width": "100%", "overflow-x": "auto"}),

        mo.md("""
        **Methodology:** Companies are ranked from
        highest to lowest using the selected metric.
        The benchmark is the unweighted arithmetic
        average of the five companies.

        These companies are a selected comparison
        group, not necessarily direct industry peers.
        Fiscal year-end dates may differ.

        Source: SEC EDGAR Company Facts API.
        """),
    ])

    return comparison_sql, comparison_data


if __name__ == "__main__":
    app.run()
