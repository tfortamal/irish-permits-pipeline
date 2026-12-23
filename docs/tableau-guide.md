# Building the Tableau dashboard (by hand, about 1 hour, works on a Mac)

The pipeline writes clean tables to `exports/`. Use **Tableau Public** (free, Mac and Windows): https://www.tableau.com/products/public/download

1. **Connect -> To a File -> Text file**, open `exports/mart_group_year.csv`. Then add `dim_employer.csv` and relate them on `group_name`. Add `mart_monthly.csv`, `mart_top_sponsors.csv`, `mart_growth.csv` and `mart_first_time_sponsors.csv` as separate data sources.
2. **Sheet "Top sponsors":** from `mart_top_sponsors`, put `group_name` on Rows and `permits_latest_year` on Columns, sort descending, keep the top 15.
3. **Sheet "Monthly trend":** from `mart_monthly`, `month_start` (continuous month) on Columns, `permits` on Rows. Add `employers` as a dual axis.
4. **Sheet "Growth 2022-2025":** from `mart_growth`, `group_name` on Rows, `change` on Columns.
5. **Sheet "First-time sponsors":** from `mart_first_time_sponsors`, `year` on Columns, `first_time_employers` on Rows as bars.
6. **Sheet "Find an employer":** from `mart_group_year`, `group_name` on Rows, `year` on Columns, `SUM(permits)` as text. Add a filter on `group_name`, set it to "Wildcard match" and show it, so anyone can type an employer name.
7. **Dashboard:** put the five sheets on one dashboard, add a `year` filter that applies to all sheets using `mart_group_year`.
8. **Publish to Tableau Public** (File -> Save to Tableau Public), copy the public link into this README, and export a screenshot to `docs/tableau-dashboard.png`.

When it is published, the CV line can honestly say "built and published a Tableau dashboard".
