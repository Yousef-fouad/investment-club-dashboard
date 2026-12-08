
from pathlib import Path

import duckdb


DB_DIR = Path(__file__).resolve().parent
DATA_DIR = DB_DIR / "data"
DATABASE = DB_DIR / "database.duckdb"

TABLES = [
    "members",
    "portfolios",
    "assets",
    "ticker_history",
    "closing_prices",
    "trades",
    "company_financials",
]


def create_tables(con):
    con.execute("""
        CREATE TABLE members (
            member_id INTEGER PRIMARY KEY,
            first_name VARCHAR NOT NULL,
            last_name VARCHAR NOT NULL,
            school_email VARCHAR NOT NULL UNIQUE,
            class_year INTEGER NOT NULL,
            join_date DATE NOT NULL
        )
    """)

    con.execute("""
        CREATE TABLE portfolios (
            portfolio_id INTEGER PRIMARY KEY,
            member_id INTEGER NOT NULL
                REFERENCES members(member_id),
            name VARCHAR NOT NULL,
            created_date DATE NOT NULL,
            strategy VARCHAR
        )
    """)

    con.execute("""
        CREATE TABLE assets (
            asset_id INTEGER PRIMARY KEY,
            name VARCHAR NOT NULL,
            asset_type VARCHAR NOT NULL
                CHECK (asset_type IN ('stock', 'ETF', 'crypto')),
            sector VARCHAR,
            CHECK (asset_type != 'crypto' OR sector IS NULL)
        )
    """)

    con.execute("""
        CREATE TABLE ticker_history (
            asset_id INTEGER NOT NULL
                REFERENCES assets(asset_id),
            start_date DATE NOT NULL,
            ticker VARCHAR NOT NULL,
            end_date DATE,
            PRIMARY KEY (asset_id, start_date),
            CHECK (
                end_date IS NULL
                OR end_date >= start_date
            )
        )
    """)

    con.execute("""
        CREATE TABLE closing_prices (
            asset_id INTEGER NOT NULL
                REFERENCES assets(asset_id),
            price_date DATE NOT NULL,
            close_price DOUBLE NOT NULL
                CHECK (close_price > 0),
            PRIMARY KEY (asset_id, price_date)
        )
    """)

    con.execute("""
        CREATE TABLE trades (
            trade_id INTEGER PRIMARY KEY,
            portfolio_id INTEGER NOT NULL
                REFERENCES portfolios(portfolio_id),
            asset_id INTEGER NOT NULL
                REFERENCES assets(asset_id),
            trade_date DATE NOT NULL,
            side VARCHAR NOT NULL
                CHECK (side IN ('buy', 'sell')),
            quantity DOUBLE NOT NULL
                CHECK (quantity > 0),
            price_per_unit DOUBLE NOT NULL
                CHECK (price_per_unit > 0),
            fee DOUBLE NOT NULL DEFAULT 0
                CHECK (fee >= 0),
            UNIQUE (portfolio_id, asset_id, trade_date)
        )
    """)

    con.execute("""
        CREATE TABLE company_financials (
            asset_id INTEGER NOT NULL
                REFERENCES assets(asset_id),
            fiscal_year INTEGER NOT NULL,
            period_start DATE NOT NULL,
            period_end DATE NOT NULL,
            revenue BIGINT NOT NULL
                CHECK (revenue > 0),
            net_income BIGINT NOT NULL,
            net_profit_margin DOUBLE NOT NULL,
            currency VARCHAR NOT NULL
                CHECK (currency = 'USD'),
            revenue_tag VARCHAR NOT NULL,
            net_income_tag VARCHAR NOT NULL,
            revenue_filing_date DATE NOT NULL,
            net_income_filing_date DATE NOT NULL,
            revenue_accession VARCHAR NOT NULL,
            net_income_accession VARCHAR NOT NULL,
            source_url VARCHAR NOT NULL,
            PRIMARY KEY (asset_id, fiscal_year),
            CHECK (period_end > period_start),
            CHECK (
                fiscal_year = EXTRACT(YEAR FROM period_end)
            ),
            CHECK (
                ABS(
                    net_profit_margin
                    - net_income * 100.0 / revenue
                ) < 0.000001
            )
        )
    """)


def load_data(con):
    for table in TABLES:
        csv_file = DATA_DIR / f"{table}.csv"

        if not csv_file.exists():
            raise FileNotFoundError(csv_file)

        con.execute(
            f"""
            INSERT INTO {table}
            SELECT *
            FROM read_csv_auto(
                ?,
                header = true,
                all_varchar = true
            )
            """,
            [str(csv_file)],
        )

        count = con.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]

        print(f"Loaded {table}: {count} rows")


def create_views(con):
    con.execute("""
        CREATE VIEW portfolio_holdings AS
        SELECT
            portfolio_id,
            asset_id,
            SUM(
                CASE
                    WHEN side = 'buy' THEN quantity
                    ELSE -quantity
                END
            ) AS units_held
        FROM trades
        GROUP BY portfolio_id, asset_id
    """)

    con.execute("""
        CREATE VIEW financial_overview AS
        SELECT
            a.asset_id,
            a.name AS company,
            t.ticker,
            a.sector,
            f.fiscal_year,
            f.period_start,
            f.period_end,
            f.revenue,
            f.net_income,
            f.net_profit_margin,
            f.currency,
            f.source_url
        FROM company_financials AS f
        INNER JOIN assets AS a
            ON f.asset_id = a.asset_id
        INNER JOIN ticker_history AS t
            ON a.asset_id = t.asset_id
            AND t.end_date IS NULL
        WHERE a.asset_type = 'stock'
    """)


def validate_database(con):
    expected_counts = {
        "members": 15,
        "portfolios": 18,
        "assets": 12,
        "ticker_history": 13,
        "closing_prices": 3340,
        "trades": 344,
        "company_financials": 30,
    }

    for table, expected in expected_counts.items():
        actual = con.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]

        assert actual == expected, (
            f"{table}: expected {expected}, got {actual}"
        )

    financial_count = con.execute("""
        SELECT COUNT(*)
        FROM company_financials
    """).fetchone()[0]

    joined_count = con.execute("""
        SELECT COUNT(*)
        FROM financial_overview
    """).fetchone()[0]

    assert financial_count == joined_count == 30

    duplicate_count = con.execute("""
        SELECT COUNT(*)
        FROM (
            SELECT asset_id, fiscal_year
            FROM financial_overview
            GROUP BY asset_id, fiscal_year
            HAVING COUNT(*) > 1
        )
    """).fetchone()[0]

    assert duplicate_count == 0

    companies = con.execute("""
        SELECT
            company,
            COUNT(*) AS records
        FROM financial_overview
        GROUP BY company
        ORDER BY company
    """).fetchall()

    assert len(companies) == 5
    assert all(count == 6 for _, count in companies)

    print("\nDatabase validation passed.")
    print(f"Financial records: {financial_count}")
    print(f"Joined records: {joined_count}")
    print(f"Duplicate records: {duplicate_count}")

    for company, count in companies:
        print(f"{company}: {count} annual records")


def build_database():
    DATABASE.unlink(missing_ok=True)

    with duckdb.connect(str(DATABASE)) as con:
        create_tables(con)
        load_data(con)
        create_views(con)
        validate_database(con)

    print("\nCreated 7 database tables successfully.")
    print("Created 2 database views successfully.")
    print(f"Database saved to: {DATABASE}")


if __name__ == "__main__":
    build_database()
