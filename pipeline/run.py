"""Run the whole pipeline after `python -m pipeline.ingest`:

  1. parse every raw Excel file into one table (permits_raw)
  2. run the SQL models in sql/ in order (silver, then gold)
  3. run the data-quality tests in sql/tests.sql (stop if any fails)
  4. export the gold tables to exports/*.csv for Power BI
  5. report gaps between the published month totals and the parsed rows

    python -m pipeline.run
"""

import duckdb

from pipeline.config import ALIASES, DATABASE, EXPORT_DIR, RAW_DIR, SQL_DIR, YEARS
from pipeline.parse import parse_file

GOLD_TABLES = ["mart_group_year", "mart_top_sponsors", "mart_growth", "mart_monthly",
               "mart_first_time_sponsors", "dim_employer"]


def load_raw(con):
    con.execute("CREATE OR REPLACE TABLE permits_raw (year INTEGER, month INTEGER, employer_raw VARCHAR, permits INTEGER)")
    for year in YEARS:
        records, layout = parse_file(RAW_DIR / f"companies_{year}.xlsx")
        con.executemany("INSERT INTO permits_raw VALUES (?, ?, ?, ?)",
                        [(year, month, employer, n) for month, employer, n in records])
        print(f"  {year}: {len(records):>6} rows ({layout} layout)")
    con.execute(f"CREATE OR REPLACE TABLE employer_groups AS SELECT * FROM read_csv('{ALIASES}', header=true)")


def run_sql_models(con):
    for path in sorted(SQL_DIR.glob("0*.sql")):
        con.execute(path.read_text())
        print(f"  ran {path.name}")


def run_tests(con):
    text = (SQL_DIR / "tests.sql").read_text()
    blocks = text.split("-- test:")[1:]
    failures = 0
    for block in blocks:
        name, query = block.split("\n", 1)
        bad_rows = con.sql(query.strip().rstrip(";")).fetchall()
        status = "PASS" if not bad_rows else f"FAIL ({len(bad_rows)} rows, e.g. {bad_rows[:2]})"
        failures += bool(bad_rows)
        print(f"  {status}  {name.strip()}")
    return len(blocks), failures


def export(con):
    EXPORT_DIR.mkdir(exist_ok=True)
    for table in GOLD_TABLES:
        con.execute(f"COPY {table} TO '{EXPORT_DIR / (table + '.csv')}' (HEADER)")
    print(f"  exported {len(GOLD_TABLES)} tables to {EXPORT_DIR}")


def summary(con):
    years = con.execute("SELECT min(year), max(year), sum(permits), count(*) FROM stg_permits").fetchone()
    spellings = con.execute("SELECT count(DISTINCT employer_name), count(DISTINCT employer_key) FROM stg_permits").fetchone()
    groups = con.execute("SELECT count(*) FROM dim_employer WHERE is_known_group").fetchone()[0]
    missing = con.execute("""
        SELECT y.year, list(m.month ORDER BY m.month)
        FROM (SELECT DISTINCT year FROM stg_permits) y, range(1, 13) m(month)
        WHERE NOT EXISTS (SELECT 1 FROM stg_permits s WHERE s.year = y.year AND s.month = m.month)
          AND make_date(y.year, m.month, 1) < (SELECT max(make_date(year, month, 1)) FROM stg_permits)
        GROUP BY y.year""").fetchall()
    print(f"\n{years[3]:,} rows, {years[2]:,} permits, {years[0]}-{years[1]}")
    print(f"{spellings[0]:,} employer spellings merged into {spellings[1]:,} employers; "
          f"{groups} legal entities mapped to named groups")
    for year, months in missing:
        print(f"Gap in the published data: {year} has no rows for month(s) {months}")


def main():
    con = duckdb.connect(str(DATABASE))
    print("1. Parse raw files"); load_raw(con)
    print("2. SQL models"); run_sql_models(con)
    print("3. Data-quality tests")
    total, failures = run_tests(con)
    if failures:
        raise SystemExit(f"{failures} of {total} tests failed: not exporting")
    print("4. Export"); export(con)
    summary(con)


if __name__ == "__main__":
    main()
