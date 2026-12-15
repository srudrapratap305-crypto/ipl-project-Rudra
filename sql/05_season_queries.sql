-- ============================================================================
-- 05_season_queries.sql : Top Performers by Season (Orange & Purple Cap)
-- ============================================================================

-- Query 6: Orange Cap Winners by Season (Top Run Scorer Per Season)
WITH season_bat AS (
    SELECT
        m.season_year,
        f.batter AS player,
        MAX(f.batting_team) AS team,
        SUM(f.batsman_runs) AS season_runs,
        SUM(f.is_ball_faced) AS balls_faced,
        ROUND((SUM(f.batsman_runs) * 100.0) / NULLIF(SUM(f.is_ball_faced), 0), 2) AS strike_rate,
        RANK() OVER (PARTITION BY m.season_year ORDER BY SUM(f.batsman_runs) DESC) AS season_rank
    FROM FACT_DELIVERY f
    JOIN DIM_MATCH m ON f.match_id = m.match_id
    WHERE f.is_super_over = 0
    GROUP BY m.season_year, f.batter
)
SELECT season_year, player, team, season_runs, balls_faced, strike_rate
FROM season_bat
WHERE season_rank = 1
ORDER BY season_year DESC;

-- Query 7: Purple Cap Winners by Season (Top Wicket Taker Per Season)
WITH season_bowl AS (
    SELECT
        m.season_year,
        f.bowler AS player,
        MAX(f.bowling_team) AS team,
        SUM(f.is_bowler_wicket) AS season_wickets,
        ROUND(SUM(f.bowler_runs_conceded) / NULLIF(SUM(f.is_legal_ball) / 6.0, 0), 2) AS economy_rate,
        RANK() OVER (
            PARTITION BY m.season_year
            ORDER BY SUM(f.is_bowler_wicket) DESC,
                     SUM(f.bowler_runs_conceded) / NULLIF(SUM(f.is_legal_ball) / 6.0, 0) ASC
        ) AS season_rank
    FROM FACT_DELIVERY f
    JOIN DIM_MATCH m ON f.match_id = m.match_id
    WHERE f.is_super_over = 0
    GROUP BY m.season_year, f.bowler
)
SELECT season_year, player, team, season_wickets, economy_rate
FROM season_bowl
WHERE season_rank = 1
ORDER BY season_year DESC;

-- Query 8: Season Scoring & Boundary Trend (2008-2024)
SELECT
    m.season_year,
    COUNT(DISTINCT m.match_id) AS matches_played,
    SUM(f.total_runs) AS total_runs_scored,
    SUM(CASE WHEN f.batsman_runs = 4 THEN 1 ELSE 0 END) AS total_fours,
    SUM(CASE WHEN f.batsman_runs = 6 THEN 1 ELSE 0 END) AS total_sixes,
    ROUND(SUM(f.total_runs) / NULLIF(SUM(f.is_legal_ball) / 6.0, 0), 2) AS tournament_run_rate
FROM FACT_DELIVERY f
JOIN DIM_MATCH m ON f.match_id = m.match_id
WHERE f.is_super_over = 0
GROUP BY m.season_year
ORDER BY m.season_year;
