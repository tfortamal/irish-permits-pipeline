from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"            # bronze: files exactly as published
DATABASE = PROJECT_DIR / "data" / "permits.duckdb"
SQL_DIR = PROJECT_DIR / "sql"
EXPORT_DIR = PROJECT_DIR / "exports"             # gold tables as CSV, for Power BI
ALIASES = PROJECT_DIR / "employer_groups.csv"    # hand-made: legal entity -> group name

YEARS = range(2018, 2027)
