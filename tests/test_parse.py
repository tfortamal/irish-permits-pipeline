import openpyxl

from pipeline.parse import month_number, parse_file


def save(rows, path):
    wb = openpyxl.Workbook()
    for row in rows:
        wb.active.append(list(row))
    wb.save(path)
    return path


def test_month_names_in_every_spelling():
    assert month_number("Jan") == 1
    assert month_number("January") == 1
    assert month_number("Permits Issued Sep") == 9
    assert month_number("Mar ") == 3
    assert month_number("Employer Name") is None
    assert month_number(2019) is None


def test_wide_layout_skips_totals(tmp_path):
    rows = [("Employer Name", "Jan", "Feb", "Mar", "Total"),
            ("Acme Ltd", 2, None, 1, 3),
            ("Beta DAC", None, 4, None, 4),
            ("Grand Total", 2, 4, 1, 7)]
    records, layout = parse_file(save(rows, tmp_path / "w.xlsx"))
    assert layout == "wide"
    assert sorted(records) == [(1, "Acme Ltd", 2), (2, "Beta DAC", 4), (3, "Acme Ltd", 1)]


def test_wide_layout_without_name_header(tmp_path):
    rows = [(None, "January", "February", "March"),
            ("Grand Total", 3, 0, 0),
            (" Acme Ltd", 3, None, None)]
    records, _ = parse_file(save(rows, tmp_path / "w2.xlsx"))
    assert records == [(1, "Acme Ltd", 3)]


def test_long_layout_with_shifted_month_heading(tmp_path):
    rows = [(None, "Year", "Month", "Total", "Employer Name"),
            (None, 2019, None, 6, None),
            (None, None, "Jan", 2, None),
            (None, None, None, 2, "Acme Ltd"),
            (None, "Nov", None, 4, None),          # heading one column to the left, as in the 2019 file
            (None, None, None, 4, "Beta DAC")]
    records, layout = parse_file(save(rows, tmp_path / "l.xlsx"))
    assert layout == "long"
    assert records == [(1, "Acme Ltd", 2), (11, "Beta DAC", 4)]
