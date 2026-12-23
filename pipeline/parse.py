"""Step 2: read each year's Excel file into one tidy table: year, month, employer, permits.

The published files use three different layouts:

  Wide (2020-2026): one row per employer, one column per month.
      Employer Name | Jan | Feb | ... | Total
  Wide with no header text over the names (2025): same, but the name column has no title.
  Long (2018-2019): month heading rows, then one row per employer with a count.
      Year | Month | Total | Employer Name
      2018 |       | 13398 |                 <- year total
           | Jan   | 1240  |                 <- month total
           |       | 1     | 360 Degrees Cycles Ltd.

parse_file() detects the layout and returns a list of (month, employer, permits).
Totals rows are skipped, so the numbers can be checked against the published totals.
"""

import openpyxl

MONTHS = {name: i + 1 for i, name in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"])}


def month_number(cell):
    """'Jan', 'January', 'Permits Issued Jan', 'Jan ' -> 1. Anything else -> None."""
    if not isinstance(cell, str):
        return None
    words = cell.lower().replace("issued", " ").split()
    for word in reversed(words):
        if word[:3] in MONTHS and (len(word) == 3 or word.startswith(word[:3]) and word.isalpha()):
            return MONTHS[word[:3]]
    return None


def is_total(text):
    return text is None or "total" in str(text).lower()


def find_header(rows):
    """Return (row index, {column: month}) for the first row with at least 3 month names."""
    for i, row in enumerate(rows[:15]):
        months = {c: month_number(cell) for c, cell in enumerate(row) if month_number(cell)}
        if len(months) >= 3:
            return i, months
    return None, None


def parse_wide(rows, header_row, month_columns):
    header = rows[header_row]
    name_col = next((c for c, cell in enumerate(header) if isinstance(cell, str) and "employer" in cell.lower()), 0)
    records = []
    for row in rows[header_row + 1:]:
        employer = row[name_col] if name_col < len(row) else None
        if is_total(employer) or not str(employer).strip():
            continue
        for col, month in month_columns.items():
            value = row[col] if col < len(row) else None
            if isinstance(value, (int, float)) and value > 0:
                records.append((month, str(employer).strip(), int(value)))
    return records


def parse_long(rows):
    header_row = next(i for i, row in enumerate(rows[:10]) if "Employer Name" in row)
    header = rows[header_row]
    total_col, name_col = header.index("Total"), header.index("Employer Name")
    records, month = [], None
    for row in rows[header_row + 1:]:
        # The month heading is usually in the Month column, but in the 2019 file
        # Nov and Dec sit one column to the left, so check the columns before the names.
        heading = next((month_number(cell) for cell in row[:name_col] if month_number(cell)), None)
        if heading:
            month = heading
            continue
        employer, count = row[name_col], row[total_col]
        if month and employer and not is_total(employer) and isinstance(count, (int, float)):
            records.append((month, str(employer).strip(), int(count)))
    return records


def parse_file(path):
    sheet = openpyxl.load_workbook(path, read_only=True, data_only=True).worksheets[0]
    rows = [tuple(r) for r in sheet.iter_rows(values_only=True)]
    if any("Employer Name" in row and "Month" in row for row in rows[:10]):
        return parse_long(rows), "long"
    header_row, month_columns = find_header(rows)
    if header_row is None:
        raise ValueError(f"Unknown layout in {path}")
    return parse_wide(rows, header_row, month_columns), "wide"
