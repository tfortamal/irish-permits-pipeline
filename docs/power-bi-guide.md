# Building the Power BI dashboard (by hand, about 1 hour)

The pipeline writes clean tables to `exports/`. Power BI Desktop runs on Windows only, so build this on a Windows PC.

1. **Get data -> Text/CSV**, load all six files from `exports/`.
2. **Model view:** relate `mart_group_year[group_name]` to `dim_employer[group_name]` (many-to-many is fine here, single direction from dim_employer).
3. **Page 1, "Who sponsors":**
   - Bar chart: `mart_top_sponsors` group_name by permits_latest_year (top 15).
   - Slicer on `mart_group_year[year]`; table of group_name and permits.
   - Card: total permits for the selected year (`SUM(mart_group_year[permits])`).
4. **Page 2, "Trend":** line chart of `mart_monthly[month_start]` against permits; add the employers column as a second line on a secondary axis.
5. **Page 3, "Growth":** bar chart from `mart_growth` (change 2022 to 2025), and a column chart of `mart_first_time_sponsors`.
6. **Search box:** a slicer on `dim_employer[display_name]` with search enabled, so a recruiter can look up any employer.
7. Save as `dashboard/irish-permits.pbix`, export one screenshot per page to `docs/`, and add them to the README.

When it is done, the CV line can honestly say "built a Power BI dashboard".
