
import marimo

__generated_with = "0.24.2"
app = marimo.App(width="full", app_title="Investment Club Research Dashboard", css_file="dashboard.css")

# CELL 1: Import libraries
@app.cell
def _():
    import marimo as mo
    import duckdb
    import altair as alt
    import polars as pl
    from pathlib import Path
    from html import escape

    dashboard_palette = {
        "Revenue": "#60a5fa",
        "Net Income": "#2dd4bf",
        "Net Profit Margin": "#c4b5fd",
        "selected": "#4ade80",
        "peer": "#64748b",
        "text": "#cbd5e1",
        "grid": "#29374e",
    }

    def section_heading(anchor, title, description):
        return mo.Html(
            f'<header class="ic-section" id="{escape(anchor)}">'
            f'<h2>{escape(title)}</h2><p>{escape(description)}</p></header>'
        )

    def financial_card(label, value, tone, icon, detail):
        return mo.Html(
            f'<article class="ic-card ic-{escape(tone)}">'
            f'<div class="ic-card-top"><span>{escape(label)}</span>'
            f'<span class="ic-icon" aria-hidden="true">{escape(icon)}</span></div>'
            f'<div class="ic-value">{escape(value)}</div>'
            f'<div class="ic-card-detail">{escape(detail)}</div></article>'
        )

    def table_cell_style(row_id, column, value):
        # Marimo applies these styles inside its table's shadow DOM.
        background = "#142137cc" if int(row_id) % 2 == 0 else "#101c30cc"
        style = {"backgroundColor": background, "color": "#e2e8f0"}
        if isinstance(value, (int, float)):
            style["textAlign"] = "right"
            style["fontVariantNumeric"] = "tabular-nums"
        if column == "Status":
            style["color"] = "#4ade80" if value == "PASS" else "#fca5a5"
            style["fontWeight"] = "700"
        return style

    return mo, duckdb, alt, pl, Path, dashboard_palette, section_heading, financial_card, table_cell_style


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
    mo.Html("""
    <header class="ic-header" id="overview">
      <div class="ic-eyebrow">Investment club · Research terminal</div>
      <h1>Investment Club Research Dashboard</h1>
      <p>Financial intelligence for student investors. Explore annual company
      performance, compare fundamentals and trace every answer to SEC data.</p>
      <div class="ic-badges">
        <span class="ic-badge ic-badge-live">● SEC EDGAR data</span>
        <span class="ic-badge">5 companies</span>
        <span class="ic-badge">FY 2020–2025 · Historical</span>
      </div>
    </header>
    <nav class="ic-nav" aria-label="Research sections">
      <a href="#financial-overview">Overview</a>
      <a href="#historical-performance">Performance</a>
      <a href="#financial-statements">Statements</a>
      <a href="#ai-research">AI research</a>
      <a href="#verification">Verification</a>
      <a href="#benchmarking">Benchmarking</a>
    </nav>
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
def _(mo, company_filter, year_filter, metric_filter, company_options, section_heading):
    _company_label = ""
    for _label, _asset_id in company_options.items():
        if _asset_id == company_filter.value:
            _company_label = _label
    selection_context = (
        f"{_company_label} | FY {year_filter.value[0]}–{year_filter.value[1]}"
        f" | {metric_filter.value}"
    )

    mo.vstack([
        section_heading("research-filters", "Research filters", "Set the scope of your financial analysis."),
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
    ]).style({"--research-panel": "1"})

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
def _(mo, financial_data, section_heading):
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

    section_heading(
        "financial-overview", f"{company_name} ({company_ticker})",
        f"{latest['sector']} · Financial overview · FY {latest_year} · Latest year in your selection",
    )

    return latest, company_name, company_ticker, latest_year


# CELL 8: Key performance indicators
@app.cell(hide_code=True)
def _(mo, latest, financial_card):
    revenue_card = financial_card(
        "Annual Revenue", f"${latest['revenue'] / 1e9:,.2f}B", "revenue", "$",
        f"FY {latest['fiscal_year']} · USD billions",
    )
    income_card = financial_card(
        "Net Income", f"${latest['net_income'] / 1e9:,.2f}B", "income", "↗",
        f"FY {latest['fiscal_year']} · USD billions",
    )
    margin_card = financial_card(
        "Net Profit Margin", f"{latest['net_profit_margin']:.2f}%", "margin", "%",
        "Net income / revenue × 100",
    )

    mo.hstack([
        revenue_card,
        income_card,
        margin_card,
    ], widths="equal").style({"--kpi-grid": "1"})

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
    section_heading,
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
            stroke="#111e32",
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
            gridOpacity=0.45,
            domainColor="#415570",
            tickColor="#415570",
        )
        .configure_view(stroke=None)
        .configure(background="#111e32")
        .configure_title(color="#e2e8f0", anchor="start", fontSize=15, offset=20)
    )

    mo.vstack([
        section_heading("historical-performance", "Historical performance", "Annual fundamentals · Hover a point to inspect the underlying value."),
        mo.ui.altair_chart(
            chart, chart_selection=False, legend_selection=False,
        ),
    ]).style({"--chart-panel": "1"})

    return


# CELL 10: Financial data table
@app.cell(hide_code=True)
def _(mo, pl, financial_data, selection_context, section_heading, table_cell_style):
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
        section_heading("financial-statements", "Annual financial statements", "Inspect, sort, search or export the selected annual records."),
        mo.ui.table(
            display_table, label=selection_context,
            format_mapping={"Fiscal Year": "{:.0f}"},
            style_cell=table_cell_style,
            show_data_types=False,
        ).style(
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
def _(mo, section_heading):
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
        section_heading("ai-research", "AI Research Assistant", "Ask a financial question. Get an answer grounded in your SEC database."),
        mo.Html("""
        <div class="ic-examples" aria-label="Suggested research questions">
          <div class="ic-example"><span>Revenue</span>What was Apple's revenue in 2025?</div>
          <div class="ic-example"><span>Profitability</span>What was NVIDIA's profit margin in 2025?</div>
          <div class="ic-example"><span>Historical trend</span>Show Amazon's revenue from 2020 to 2025.</div>
        </div>
        """),
        mo.md("""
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
    ]).style({"--ai-panel": "1"})

    return ai_question,


# CELL 14: Interpret the user's question
@app.cell
def _(mo, ai_question, interpret_question):
    mo.stop(ai_question.value is None)

    ai_parameters = None
    ai_error = None

    try:
        with mo.status.spinner(title="Interpreting your question and checking supported scope…"):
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
        mo.md(ai_error or "").style({
            "background": "#362c19", "color": "#fde68a", "border": "1px solid #896632",
            "border-radius": "10px", "padding": "16px",
        }),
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
        mo.md("\n\n".join(ai_answer_lines)).style({
            "background": "#102f29", "color": "#a7f3d0", "border": "1px solid #286e50",
            "border-radius": "10px", "padding": "18px", "font-size": "1.1rem",
        }),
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
    ]).style({"--ai-panel": "1"})

    return


# CELL 17: Independent Python and SQL verification
@app.cell
def _(mo, Path, financial_data, company_filter, year_filter, selection_context, section_heading, table_cell_style):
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
        section_heading("verification", "Financial Data Verification", "Independent Python recalculation compared with SQL · Updates with your filters."),
        mo.md("""

        Net profit margins are independently
        recalculated in Python directly from
        the SEC CSV file and compared with
        the SQL query results.

        The check updates automatically when
        the selected company or fiscal years
        change.
        """),

        mo.md(
            (
                "PASS: All selected annual margins "
                "agree between Python and SQL."
                if verification_passed
                else "FAIL: A discrepancy was detected."
            ),
        ).style({
            "background": "#102f29" if verification_passed else "#3b1d29",
            "color": "#a7f3d0" if verification_passed else "#fecaca",
            "border": "1px solid " + ("#286e50" if verification_passed else "#9d4150"),
            "border-radius": "10px", "padding": "18px", "font-weight": "700",
        }),

        mo.ui.table(verification_results, label=selection_context, style_cell=table_cell_style).style(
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
    section_heading,
    financial_card,
    table_cell_style,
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
            gridOpacity=0.45,
            domainColor="#415570",
            tickColor="#415570",
        )
        .configure_view(stroke=None)
        .configure(background="#111e32")
        .configure_title(color="#e2e8f0", anchor="start", fontSize=15, offset=20)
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
        section_heading("benchmarking", "Cross-Company Financial Comparison", "Rank the five supported companies against an unweighted benchmark."),
        mo.md(f"""

        Compare the five supported companies using
        **{metric_filter.value}** for fiscal year
        **{_comparison_year}**.

        The selected company is highlighted in green.
        Change the research filters above to update
        this comparison.
        """),

        mo.hstack([
            financial_card(
                "Selected Company", _selected["Company"], "success", "◎", _selected["Ticker"],
            ),
            financial_card(
                "Company Ranking", f"{_selected_rank} of {len(_rows)}", "neutral", "#", "Highest to lowest",
            ),
            financial_card(
                "Selected Company Value", _format(_selected["Value"]), "revenue" if metric_filter.value == "Revenue" else "income" if metric_filter.value == "Net Income" else "margin", "◈", metric_filter.value,
            ),
            financial_card(
                "Five-Company Average", _format(_average), "neutral", "≈", f"FY {_comparison_year} · Unweighted",
            ),
        ], widths="equal").style({"--benchmark-grid": "1"}),

        mo.ui.altair_chart(
            _chart,
            chart_selection=False,
            legend_selection=False,
        ).style({"--chart-panel": "1"}),

        mo.md("### Financial Rankings"),

        mo.ui.table(
            _ranking_table,
            label=f"{selection_context} | Benchmark FY {_comparison_year}",
            style_cell=table_cell_style,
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
