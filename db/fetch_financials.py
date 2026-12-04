
import csv
import os
import time
from datetime import date
from pathlib import Path

import requests


DATA_DIR = Path(__file__).resolve().parent / "data"
OUTPUT_FILE = DATA_DIR / "company_financials.csv"

COMPANIES = {
    1: ("AAPL", "0000320193"),
    2: ("MSFT", "0000789019"),
    3: ("GOOGL", "0001652044"),
    4: ("AMZN", "0001018724"),
    5: ("NVDA", "0001045810"),
}

START_YEAR = 2020
END_YEAR = 2025

REVENUE_TAGS = [
    "RevenueFromContractWithCustomerExcludingAssessedTax",
    "RevenueFromContractWithCustomerIncludingAssessedTax",
    "Revenues",
    "SalesRevenueNet",
]

INCOME_TAGS = [
    "NetIncomeLoss",
    "ProfitLoss",
]


def fetch_company_facts(cik):
    url = (
        "https://data.sec.gov/api/xbrl/"
        f"companyfacts/CIK{cik}.json"
    )

    response = requests.get(
        url,
        headers={
            "User-Agent": os.environ["SEC_USER_AGENT"],
            "Accept": "application/json",
        },
        timeout=60,
    )

    response.raise_for_status()
    return response.json()["facts"]["us-gaap"]


def annual_facts(facts, tags):
    results = {}

    for priority, tag in enumerate(tags):
        records = (
            facts.get(tag, {})
            .get("units", {})
            .get("USD", [])
        )

        for record in records:
            if record.get("form") != "10-K":
                continue

            if record.get("fp") != "FY":
                continue

            if "start" not in record or "end" not in record:
                continue

            start = date.fromisoformat(record["start"])
            end = date.fromisoformat(record["end"])
            duration = (end - start).days

            if not 350 <= duration <= 380:
                continue

            year = end.year

            if not START_YEAR <= year <= END_YEAR:
                continue

            period = (record["start"], record["end"])

            candidate = {
                "value": record["val"],
                "filed": record["filed"],
                "accession": record["accn"],
                "tag": tag,
                "priority": priority,
            }

            previous = results.get(period)

            if previous is None or (
                candidate["filed"],
                -candidate["priority"],
                candidate["accession"],
            ) > (
                previous["filed"],
                -previous["priority"],
                previous["accession"],
            ):
                results[period] = candidate

    return results


def collect_financials():
    rows = []

    for asset_id, (ticker, cik) in COMPANIES.items():
        print(f"Downloading {ticker}...")

        facts = fetch_company_facts(cik)

        revenues = annual_facts(facts, REVENUE_TAGS)
        incomes = annual_facts(facts, INCOME_TAGS)

        matching_periods = sorted(
            revenues.keys() & incomes.keys()
        )

        for period in matching_periods:
            revenue_fact = revenues[period]
            income_fact = incomes[period]

            revenue = revenue_fact["value"]
            net_income = income_fact["value"]

            if revenue <= 0:
                continue

            rows.append({
                "asset_id": asset_id,
                "fiscal_year": int(period[1][:4]),
                "period_start": period[0],
                "period_end": period[1],
                "revenue": revenue,
                "net_income": net_income,
                "net_profit_margin": (
                    net_income / revenue * 100
                ),
                "currency": "USD",
                "revenue_tag": revenue_fact["tag"],
                "net_income_tag": income_fact["tag"],
                "revenue_filing_date": revenue_fact["filed"],
                "net_income_filing_date": income_fact["filed"],
                "revenue_accession": revenue_fact["accession"],
                "net_income_accession": income_fact["accession"],
                "source_url": (
                    "https://data.sec.gov/api/xbrl/"
                    f"companyfacts/CIK{cik}.json"
                ),
            })

        time.sleep(0.5)

    return rows


def validate_financials(rows):
    expected = {
        (asset_id, year)
        for asset_id in COMPANIES
        for year in range(START_YEAR, END_YEAR + 1)
    }

    actual = {
        (row["asset_id"], row["fiscal_year"])
        for row in rows
    }

    if len(actual) != len(rows):
        raise ValueError(
            "Duplicate company-year records detected."
        )

    if expected != actual:
        raise ValueError(
            f"Missing records: {sorted(expected - actual)}; "
            f"Unexpected records: {sorted(actual - expected)}"
        )

    for row in rows:
        assert row["revenue"] > 0
        assert row["currency"] == "USD"

        calculated_margin = (
            row["net_income"] / row["revenue"] * 100
        )

        assert abs(
            row["net_profit_margin"] - calculated_margin
        ) < 0.000001

    print("Validation passed.")


def save_financials(rows):
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    rows.sort(
        key=lambda row: (
            row["asset_id"],
            row["fiscal_year"],
        )
    )

    with OUTPUT_FILE.open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(rows[0].keys()),
        )

        writer.writeheader()
        writer.writerows(rows)

    print(f"Saved {len(rows)} records.")
    print(f"File: {OUTPUT_FILE}")


def main():
    rows = collect_financials()
    validate_financials(rows)
    save_financials(rows)


if __name__ == "__main__":
    main()
