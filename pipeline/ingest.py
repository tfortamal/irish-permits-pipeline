"""Step 1 (bronze): download the official "permits issued to companies" files, unchanged.

The Department of Enterprise publishes one page per year with an Excel file of
permits issued to each employer. File names change between years, so we read
each year's page and pick the link whose name mentions "compan".

    python -m pipeline.ingest
"""

import re

import requests

from pipeline.config import RAW_DIR, YEARS

SITE = "https://enterprise.gov.ie"
PAGE = SITE + "/en/publications/employment-permit-statistics-{year}.html"


def company_file_url(year):
    html = requests.get(PAGE.format(year=year), timeout=60).text
    links = re.findall(r'href="([^"]+\.xlsx)"', html)
    company_links = [link for link in links if "compan" in link.lower()]
    if not company_links:
        raise RuntimeError(f"No company file found on the {year} page")
    return SITE + company_links[0]


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for year in YEARS:
        url = company_file_url(year)
        content = requests.get(url, timeout=120).content
        (RAW_DIR / f"companies_{year}.xlsx").write_bytes(content)
        print(f"{year}: {len(content) / 1024:.0f} KB from {url}")


if __name__ == "__main__":
    main()
