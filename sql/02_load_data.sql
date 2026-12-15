-- ============================================================================
-- 02_load_data.sql : Oracle Data Loading & Post-Load Reconciliation Checks
-- ============================================================================
-- Load processed CSV files (data/processed/cleaned_matches.csv and
-- data/processed/cleaned_deliveries.csv) using Oracle SQL*Loader (sqlldr)
-- or Oracle External Tables / SQL Developer Import Wizard.
--
-- Example SQL*Loader control parameters:
--   OPTIONS (SKIP=1, DIRECT=TRUE)
--   LOAD DATA INFILE 'cleaned_matches.csv' INTO TABLE DIM_MATCH
--   FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
--
-- Post-Load Reconciliation & Referential Integrity Verification:

-- 1. Verify row counts match cleaned CSVs (1,095 matches, 260,920 deliveries)
SELECT 'DIM_MATCH' AS table_name, COUNT(*) AS row_count FROM DIM_MATCH
UNION ALL
SELECT 'FACT_DELIVERY' AS table_name, COUNT(*) AS row_count FROM FACT_DELIVERY;

-- 2. Verify zero orphan deliveries (Referential Integrity)
SELECT COUNT(*) AS orphan_delivery_count
FROM FACT_DELIVERY f
LEFT JOIN DIM_MATCH m ON f.match_id = m.match_id
WHERE m.match_id IS NULL;

-- 3. Verify total main-innings batsman runs conservation (= 329,798)
SELECT SUM(batsman_runs) AS total_main_innings_runs
FROM FACT_DELIVERY
WHERE is_super_over = 0;

-- 4. Verify total main-innings bowler wickets conservation (= 11,795)
SELECT SUM(is_bowler_wicket) AS total_main_bowler_wickets
FROM FACT_DELIVERY
WHERE is_super_over = 0;

-- 5. Populate Dimension Lookup Tables from Cleaned Core Tables
INSERT INTO DIM_TEAM (team_name)
SELECT DISTINCT team_name FROM (
    SELECT team1 AS team_name FROM DIM_MATCH
    UNION
    SELECT team2 AS team_name FROM DIM_MATCH
);

INSERT INTO DIM_VENUE (venue_name, city)
SELECT DISTINCT venue, city FROM DIM_MATCH;
COMMIT;
