"""Offline regression checks for external-user feedback changes."""

from types import SimpleNamespace
from unittest.mock import patch

import marimo

import ai_assistant as ai
import dashboard


def main():
    states = [
        (1, 2020, 2025, "Revenue"),
        (2, 2021, 2023, "Net Income"),
        (5, 2025, 2025, "Net Profit Margin"),
        (4, 2022, 2022, "Net Income"),
        (3, 2020, 2024, "Revenue"),
        (1, 2025, 2025, "Net Profit Margin"),
        (2, 2020, 2025, "Revenue"),
        (1, 2020, 2025, "Revenue"),
    ]
    original_table = marimo.ui.table
    tables = []

    def capture_table(data, *args, **kwargs):
        if hasattr(data, "to_dicts"):
            rows = data.to_dicts()
        else:
            rows = data
        tables.append((rows, kwargs.get("label", "")))
        return original_table(data, *args, **kwargs)

    for asset, start, end, metric in states:
        tables.clear()
        with patch.object(marimo.ui, "table", side_effect=capture_table):
            _, values = dashboard.app.run(defs={
                "company_filter": SimpleNamespace(value=asset),
                "year_filter": SimpleNamespace(value=[start, end]),
                "metric_filter": SimpleNamespace(value=metric),
            })
        assert len(tables) == 3
        assert values["verification_passed"]
        assert len(tables[0][0]) == len(tables[1][0]) == end - start + 1
        assert len(tables[2][0]) == 5
        for rows, label in tables:
            assert values["latest"]["company"] in label
            assert str(start) in label and str(end) in label and metric in label
        for row in values["financial_data"].to_dicts():
            assert row["asset_id"] == asset
            assert start <= row["fiscal_year"] <= end
        assert values["comparison_data"]["fiscal_year"].to_list() == [end] * 5
        column = {"Revenue": "revenue", "Net Income": "net_income",
                  "Net Profit Margin": "net_profit_margin"}[metric]
        ranked = values["comparison_data"].sort(column, descending=True).to_dicts()
        for index, row in enumerate(tables[2][0]):
            assert row["Company"] == ranked[index]["company"]
            assert row["Rank"] == index + 1
        print(f"PASS: {values['selection_context']}; 3 table contexts, rows, ranks and verification agree")

    for question, year in [
        ("What was Apple's revenue in 2030?", "2030"),
        ("Show Amazon revenue in 2019", "2019"),
        ("Forecast Microsoft revenue from 2026 to 2030", "2026"),
    ]:
        with patch.object(ai, "make_client") as client:
            try:
                ai.interpret_question(question)
            except ValueError as error:
                message = str(error)
                assert year in message and "2020–2025" in message
                assert "does not provide forecasts" in message
                assert "Supported companies" in message
            else:
                raise AssertionError("Unsupported year accepted")
            client.assert_not_called()
    print("PASS: unsupported years identified with historical scope, company list and no forecasts; no API calls")

    for company in ["Tesla", "Berkshire Hathaway"]:
        question = f"What was {company}'s revenue in 2025?"
        try:
            ai.validate_reply({"error": "unsupported_company", "company": company}, question)
        except ValueError as error:
            message = str(error)
            assert "Unsupported company: " + company in message
            assert "Apple" in message and "NVIDIA" in message and "2020–2025" in message
        else:
            raise AssertionError("Unsupported company accepted")
    print("PASS: unsupported-company messages identify the requested company and list supported scope")
    print("Feedback regression checks passed; no paid API calls or source data changes")


if __name__ == "__main__":
    main()
