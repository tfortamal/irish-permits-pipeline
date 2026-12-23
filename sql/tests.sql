-- Data-quality tests. Each query returns the rows that BREAK a rule, so a passing
-- test returns nothing. Each test starts with a "test:" comment line.

-- test: months are between 1 and 12
SELECT * FROM stg_permits WHERE month NOT BETWEEN 1 AND 12;

-- test: permit counts are positive
SELECT * FROM stg_permits WHERE permits <= 0;

-- test: one row per year, month and spelling of an employer
SELECT year, month, employer_key, employer_name, count(*) AS n
FROM stg_permits GROUP BY ALL HAVING count(*) > 1;

-- test: every employer in the facts has a row in dim_employer
SELECT DISTINCT p.employer_key FROM stg_permits p
LEFT JOIN dim_employer d USING (employer_key) WHERE d.employer_key IS NULL;

-- test: dim_employer has one row per employer_key
SELECT employer_key, count(*) FROM dim_employer GROUP BY 1 HAVING count(*) > 1;

-- test: no "total" rows leaked in as employers
SELECT DISTINCT employer_name FROM stg_permits WHERE lower(employer_name) LIKE '%total%';

-- test: cleaning loses no permits
SELECT r.year, r.raw_permits, s.clean_permits
FROM (SELECT year, sum(permits) AS raw_permits FROM permits_raw GROUP BY year) r
JOIN (SELECT year, sum(permits) AS clean_permits FROM stg_permits GROUP BY year) s USING (year)
WHERE r.raw_permits <> s.clean_permits;

-- test: every year has at least 2,000 employers (catches a file that failed to parse)
SELECT year, count(DISTINCT employer_key) FROM stg_permits GROUP BY year HAVING count(DISTINCT employer_key) < 2000;
