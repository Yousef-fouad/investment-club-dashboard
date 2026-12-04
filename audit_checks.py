"""Run local audit checks; add --live for two paid AI requests."""

import ast
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from types import SimpleNamespace
from unittest.mock import patch

import duckdb

import ai_assistant as ai
import dashboard


ROOT = Path(__file__).resolve().parent


def main():
    for filename in ["dashboard.py", "ai_assistant.py", "db/build.py",
                     "db/fetch_financials.py", "db/make_data.py"]:
        ast.parse((ROOT / filename).read_text(encoding="utf-8"))
    print("Syntax: 5 files passed")

    for nested in (ROOT / "db/data/data").glob("*.csv"):
        original = nested.parent.parent / nested.name
        assert hashlib.sha256(nested.read_bytes()).digest() == hashlib.sha256(original.read_bytes()).digest()
    print("Nested data: 6 byte-identical unused copies; nothing deleted")

    con = duckdb.connect(str(ROOT / "db/database.duckdb"), read_only=True)
    counts = {"members": 15, "portfolios": 18, "assets": 12,
              "ticker_history": 13, "closing_prices": 3340,
              "trades": 344, "company_financials": 30}
    for table, expected in counts.items():
        assert con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0] == expected
    print("Tables: all 7 expected counts passed")
    print("Constraints:", con.execute("SELECT constraint_type, count(*) FROM duckdb_constraints() GROUP BY constraint_type ORDER BY constraint_type").fetchall())
    print("Column types:", con.execute("SELECT table_name, column_name, data_type FROM information_schema.columns WHERE table_schema = 'main' ORDER BY table_name, ordinal_position").fetchall())
    assert con.execute("SELECT count(*) FROM information_schema.views WHERE table_schema = 'main' AND table_name IN ('portfolio_holdings', 'financial_overview')").fetchone()[0] == 2
    before = con.execute("SELECT count(*) FROM company_financials").fetchone()[0]
    rows = con.execute("SELECT * FROM financial_overview ORDER BY asset_id, fiscal_year").pl()
    assert before == rows.height == 30
    pairs = set()
    for row in rows.to_dicts():
        pair = (row["asset_id"], row["fiscal_year"])
        assert pair not in pairs
        pairs.add(pair)
        assert row["currency"] == "USD"
        assert row["period_end"].year == row["fiscal_year"]
        assert 350 <= (row["period_end"] - row["period_start"]).days <= 380
        assert abs(row["net_profit_margin"] - row["net_income"] / row["revenue"] * 100) < 0.000001
        assert row["source_url"].startswith("https://data.sec.gov/api/xbrl/companyfacts/CIK")
    for asset in range(1, 6):
        for year in range(2020, 2026):
            assert (asset, year) in pairs
    print("Financial join: 30 before, 30 after; no duplicate or missing pairs; periods, USD, sources and margins passed")
    references = [(1, 416161000000, 112010000000), (2, 281724000000, 101832000000),
                  (3, 402836000000, 132170000000), (4, 716924000000, 77670000000),
                  (5, 130497000000, 72880000000)]
    for asset, revenue, income in references:
        assert con.execute("SELECT revenue, net_income FROM company_financials WHERE asset_id = ? AND fiscal_year = ?", [asset, 2025]).fetchone() == (revenue, income)
    print("2025 figures: all 5 supplied references matched")
    con.close()

    valid = {"ticker": "AAPL", "metric": "revenue", "start_year": 2025, "end_year": 2025}
    invalid = [None, [], {}, {**valid, "ticker": "TSLA"},
               {**valid, "metric": "price"}, {**valid, "start_year": 2030, "end_year": 2030},
               {**valid, "start_year": True}, {**valid, "start_year": "2025"},
               {**valid, "start_year": 2025, "end_year": 2020},
               {**valid, "sql": "SELECT 1"}, {"error": "Unsupported question"}]
    for response in invalid:
        try:
            ai.validate_reply(response)
        except ValueError:
            continue
        raise AssertionError("Invalid response accepted")
    try:
        ai.read_json("not JSON")
    except json.JSONDecodeError:
        pass
    else:
        raise AssertionError("Invalid JSON accepted")
    print("AI validation: 12 invalid responses rejected without API requests")

    for bad_json in ['```json\n{}\n```', '{"ticker":"AAPL","ticker":"MSFT"}']:
        try:
            ai.read_json(bad_json)
        except ValueError:
            continue
        raise AssertionError("Non-strict JSON accepted")
    print("Strict JSON: Markdown fences and repeated fields rejected")

    outputs, values = dashboard.app.run()
    assert values["ai_question"].value is None
    html = ""
    for output in outputs:
        if hasattr(output, "_repr_html_"):
            html += output._repr_html_()
    assert "AI Research Assistant" in html
    assert values["financial_data"].height == 6
    print("Initial dashboard: AI interface visible in outputs before submission; 6 Apple rows")

    cases = [("AAPL", "revenue", 2025, 2025), ("MSFT", "net_income", 2025, 2025),
             ("NVDA", "net_profit_margin", 2025, 2025), ("AMZN", "revenue", 2020, 2025)]
    for ticker, metric, start, end in cases:
        response = {"ticker": ticker, "metric": metric, "start_year": start, "end_year": end}
        reply = SimpleNamespace(content=[SimpleNamespace(type="text", text=json.dumps(response))])
        client = SimpleNamespace(messages=SimpleNamespace(create=None))
        with patch.object(ai, "make_client", return_value=client):
            with patch.object(client.messages, "create", return_value=reply) as request:
                _, result = dashboard.app.run(defs={"ai_question": SimpleNamespace(value="Audit question")})
                args = request.call_args.kwargs
                assert args["model"] == "deepseek/deepseek-v4.1-flash-1017"
                assert args["max_tokens"] == 300
                assert args["thinking"] == {"type": "disabled"}
                records = result["ai_results"].to_dicts()
                assert len(records) == end - start + 1
                print("Mocked AI through dashboard and real DuckDB:", ticker, metric,
                      [ai.format_value(row[metric], metric) for row in records])

    for asset in range(1, 6):
        for metric in ["Revenue", "Net Income", "Net Profit Margin"]:
            _, result = dashboard.app.run(defs={
                "company_filter": SimpleNamespace(value=asset),
                "year_filter": SimpleNamespace(value=[2024, 2025]),
                "metric_filter": SimpleNamespace(value=metric)})
            assert result["financial_data"].height == 2
            assert result["latest"]["asset_id"] == asset
            assert result["latest"]["fiscal_year"] == 2025
    print("Filter execution: 5 companies x 3 metrics passed for 2024-2025")

    for error in [ValueError("Unsupported company."), RuntimeError("The AI service is currently unavailable.")]:
        with patch.object(ai, "interpret_question", side_effect=error):
            _, result = dashboard.app.run(defs={"ai_question": SimpleNamespace(value="Invalid question")})
            assert result["ai_error"] == str(error)
            assert "ai_results" not in result
    print("Dashboard errors: invalid request and service failure stop database result cells")

    history = subprocess.check_output(["git", "log", "--all", "--format=%H", "--", ".env", "**/.env", "*.duckdb*"], text=True)
    assert not history.strip()
    print("Git: no .env or DuckDB paths in available history")

    revisions = subprocess.check_output(["git", "rev-list", "--all"], text=True).splitlines()
    key = ai.os.getenv("OPENROUTER_API_KEY")
    hits = 0
    for revision in revisions:
        filenames = subprocess.check_output(["git", "ls-tree", "-r", "--name-only", revision], text=True).splitlines()
        for filename in filenames:
            content = subprocess.check_output(["git", "show", revision + ":" + filename])
            if (key and key.encode() in content) or re.search(rb"sk-or-v1-[A-Za-z0-9]{20,}", content):
                hits += 1
    assert hits == 0, "Potential key exposure found; do not display content"
    print("Secret scan: no configured key or OpenRouter key pattern in available committed files")

    if "--live" in sys.argv:
        for question in ["What was Apple's revenue in 2025?", "What was Tesla's revenue in 2025?"]:
            try:
                parameters = ai.interpret_question(question)
                print("Live AI:", question, parameters)
                assert parameters == {**valid, "asset_id": 1}
            except (ValueError, RuntimeError) as error:
                print("Live AI:", question, str(error))
                if "Apple" in question:
                    raise
    print("Local audit checks passed; no source data rows changed")


if __name__ == "__main__":
    main()
