-- One row per employer_key: the most common spelling as the display name, and a
-- group name (Amazon, Google, ...) from the hand-made employer_groups.csv. Employers
-- not in that file are their own group.

CREATE OR REPLACE TABLE dim_employer AS
WITH spellings AS (
    SELECT employer_key, employer_name, sum(permits) AS permits,
           row_number() OVER (PARTITION BY employer_key ORDER BY sum(permits) DESC, employer_name) AS rank
    FROM stg_permits
    GROUP BY employer_key, employer_name
),
grouped AS (
    SELECT s.employer_key, s.employer_name AS display_name,
           (SELECT g.group_name FROM employer_groups g
            WHERE s.employer_key || ' ' LIKE g.pattern ORDER BY g.group_name LIMIT 1) AS matched_group
    FROM spellings s
    WHERE s.rank = 1
)
SELECT employer_key, display_name, coalesce(matched_group, display_name) AS group_name,
       matched_group IS NOT NULL AS is_known_group
FROM grouped;
