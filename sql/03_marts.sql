-- Gold layer: small tables that answer real questions. Each is exported to CSV for Power BI.

-- Permits per employer group per year.
CREATE OR REPLACE TABLE mart_group_year AS
SELECT d.group_name, p.year, sum(p.permits) AS permits
FROM stg_permits p JOIN dim_employer d USING (employer_key)
GROUP BY ALL;

-- Top 25 sponsors in the latest year, with their earlier years for comparison.
CREATE OR REPLACE TABLE mart_top_sponsors AS
WITH latest AS (SELECT max(year) AS year FROM stg_permits)
SELECT
    g.group_name,
    sum(g.permits) FILTER (WHERE g.year = (SELECT year FROM latest))     AS permits_latest_year,
    sum(g.permits) FILTER (WHERE g.year = (SELECT year FROM latest) - 1) AS permits_previous_year,
    sum(g.permits) FILTER (WHERE g.year = (SELECT year FROM latest) - 3) AS permits_three_years_before,
    count(DISTINCT g.year)                                              AS years_sponsoring
FROM mart_group_year g
GROUP BY g.group_name
ORDER BY permits_latest_year DESC NULLS LAST
LIMIT 25;

-- Fastest-growing sponsors: 2025 vs 2022 (full years), at least 20 permits in 2025.
CREATE OR REPLACE TABLE mart_growth AS
SELECT
    group_name,
    sum(permits) FILTER (WHERE year = 2022) AS permits_2022,
    sum(permits) FILTER (WHERE year = 2025) AS permits_2025,
    sum(permits) FILTER (WHERE year = 2025) - coalesce(sum(permits) FILTER (WHERE year = 2022), 0) AS change
FROM mart_group_year
GROUP BY group_name
HAVING sum(permits) FILTER (WHERE year = 2025) >= 20
ORDER BY change DESC
LIMIT 25;

-- Total permits per month (seasonality and trend).
CREATE OR REPLACE TABLE mart_monthly AS
SELECT year, month, make_date(year, month, 1) AS month_start, sum(permits) AS permits,
       count(DISTINCT employer_key) AS employers
FROM stg_permits
GROUP BY ALL
ORDER BY year, month;

-- Employers sponsoring for the first time each year (first year seen in the data;
-- 2018 is the first year of data, so it is left out).
CREATE OR REPLACE TABLE mart_first_time_sponsors AS
WITH first_seen AS (
    SELECT employer_key, min(year) AS first_year FROM stg_permits GROUP BY employer_key
)
SELECT first_year AS year, count(*) AS first_time_employers
FROM first_seen
WHERE first_year > 2018
GROUP BY first_year
ORDER BY first_year;
