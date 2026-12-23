# Irish Employment Permits Data Pipeline

A small, tested data pipeline over the **official Irish employment permit statistics**: every permit issued to every employer, 2018 to November 2026, as published by the Department of Enterprise, Tourism and Employment. It answers questions such as "who sponsors the most permits?", "who is growing?" and "how many employers sponsor for the first time each year?".

![Permits per month](docs/monthly_permits.png)

## Pipeline

```
DETE website (9 Excel files, 3 different layouts)
  -> ingest.py      bronze: download each year's file unchanged
  -> parse.py       detect the layout, turn every file into year | month | employer | permits
  -> DuckDB
       sql/01_staging.sql    silver: clean names into one key per employer
       sql/02_employers.sql  one row per employer + group (Amazon, Google, ...)
       sql/03_marts.sql      gold: top sponsors, growth, monthly trend, first-time sponsors
       sql/tests.sql         8 data-quality tests; nothing is exported if one fails
  -> exports/*.csv  for Power BI (guide in docs/power-bi-guide.md)
```

Run it:

```bash
pip install -r requirements.txt
python -m pipeline.ingest     # downloads 9 files (about 3 MB)
python -m pipeline.run        # parse, model, test, export
python -m pipeline.charts     # README charts
python -m pytest -q           # parser unit tests
```

A GitHub Actions schedule reruns the whole pipeline on the 5th of every month, after the department updates its files.

## Numbers

| | |
|---|---|
| Rows (employer x month) | 103,151 |
| Permits | 239,034 |
| Employer name spellings merged into employers | 25,609 into 22,910 |
| Data-quality tests | 8 of 8 passing |
| Parser unit tests | 4 passing |

Permits per year: 2018: 13,395 · 2019: 14,851 (August missing, see below) · 2020: 16,420 · 2021: 16,272 · 2022: 39,943 · 2023: 30,967 · 2024: 39,374 · 2025: 31,024 · 2026 (Jan-Nov): 36,788.

![Top sponsors 2026](docs/top_sponsors_2026.png)

In technology and semiconductors, the biggest sponsors in 2026 (January to November) were Qualcomm (135), Applied Materials (114), Microsoft (113), Analog Devices (98) and Intel (89).

## Problems found in the published data

Real data is messy. The parser and tests handle these, and they are reported rather than hidden:

1. **Three layouts across nine years.** 2018-2019 list employers under month headings. 2020-2024 have one column per month. 2025 has no title over the name column. `parse.py` detects which layout a file uses.
2. **August 2019 is missing.** The 2019 file states a year total of 16,383, but its monthly blocks add up to only 14,854, and there is no August block. The pipeline reports this gap; the 2019 figures above are therefore about 1,500 permits low.
3. **Month headings in the wrong column.** In the 2019 file, the November and December headings sit one column to the left of the others. An earlier version of the parser counted those months as October; the unit test `test_long_layout_with_shifted_month_heading` now guards against it.
4. **Junk employer names.** One 2025 row is named only `Company"`. The test "cleaning loses no permits" caught the first version of the staging model silently dropping it. It is now kept under "unnamed employer".
5. **Many spellings of one employer** ("AMAZON DATA SERVICES IRELAND LTD", "Amazon Data Services Ireland Limited"). The SQL removes case, punctuation and legal endings (Limited, Ltd, DAC, UC, PLC). Group names for large employers with several legal entities come from the hand-made `employer_groups.csv`.
6. **Small differences from published totals**, for example 39,374 parsed against 39,390 published for 2024, from rows that have a count but no employer name.

## Limits

- Name cleaning is rule-based. Two different employers with the same name after cleaning would be merged, and some renamed companies stay separate. Groups exist only for the employers listed in `employer_groups.csv`.
- Counts are permits **issued**, not people employed; one person can receive a new permit and a renewal.

## Data

[DETE employment permit statistics](https://enterprise.gov.ie/en/what-we-do/workplace-and-skills/employment-permits/statistics/), published by the Government of Ireland.

Built with AI-assisted development (Claude Code). MIT licence.
