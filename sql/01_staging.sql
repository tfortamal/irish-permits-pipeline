-- Silver layer: clean employer names so the same employer matches across years.
--
-- The published files spell names differently from year to year:
--   "Amazon Data Services Ireland Limited", "AMAZON DATA SERVICES IRELAND LTD", " Amazon Data Services Ireland Ltd."
-- employer_key is a normalised version: lower case, no punctuation, no legal
-- endings (limited, ltd, dac, uc, plc, unlimited company, ...).

CREATE OR REPLACE TABLE stg_permits AS
WITH cleaned AS (
    SELECT
        year,
        month,
        trim(regexp_replace(employer_raw, '\s+', ' ', 'g')) AS employer_name,
        permits,
        lower(employer_raw) AS name_lower
    FROM permits_raw
),
keyed AS (
    SELECT
        *,
        trim(regexp_replace(
            regexp_replace(
                regexp_replace(name_lower, '[^a-z0-9& ]', ' ', 'g'),        -- punctuation -> space
                '\b(unlimited company|limited|ltd|dac|uc|plc|unlimited|company|t a)\b', ' ', 'g'),
            '\s+', ' ', 'g')) AS employer_key
    FROM cleaned
)
SELECT
    year,
    month,
    -- A few source rows have no real name (e.g. 'Company"' in 2025). Keep their
    -- permits under one label instead of dropping them.
    CASE WHEN employer_key = '' THEN 'unnamed employer' ELSE employer_key END AS employer_key,
    employer_name,
    sum(permits) AS permits          -- a few files list one employer twice in a month
FROM keyed
GROUP BY ALL;
