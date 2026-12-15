-- ============================================================================
-- 04_bowling_queries.sql : Oracle SQL Bowling Aggregates & Tie-Aware Ranks
-- ============================================================================

-- Query 4: Career Bowling Leaderboard (Preserving Ties with RANK & DENSE_RANK)
-- Note: SP Narine and R Ashwin both have 180 wickets -> both receive Rank 5!
WITH bowl_agg AS (
    SELECT
        bowler AS player,
        COUNT(DISTINCT match_id) AS matches_bowled,
        SUM(is_legal_ball) AS legal_balls,
        SUM(bowler_runs_conceded) AS runs_conceded,
        SUM(is_bowler_wicket) AS wickets,
        SUM(CASE WHEN total_runs = 0 THEN 1 ELSE 0 END) AS dot_balls
    FROM FACT_DELIVERY
    WHERE is_super_over = 0
    GROUP BY bowler
)
SELECT
    RANK() OVER (ORDER BY wickets DESC) AS wickets_rank,
    DENSE_RANK() OVER (ORDER BY wickets DESC) AS wickets_dense_rank,
    player,
    matches_bowled,
    FLOOR(legal_balls / 6) || '.' || MOD(legal_balls, 6) AS overs_bowled,
    runs_conceded,
    wickets,
    ROUND(runs_conceded / NULLIF(legal_balls / 6.0, 0), 2) AS economy_rate,
    ROUND(runs_conceded / NULLIF(wickets, 0), 2) AS bowling_average,
    ROUND(legal_balls / NULLIF(wickets, 0), 2) AS bowling_strike_rate,
    dot_balls
FROM bowl_agg
ORDER BY wickets DESC, economy_rate ASC
FETCH FIRST 25 ROWS ONLY;

-- Query 5: Death-Overs Bowling Specialists (Overs 16-20, Minimum 200 Legal Balls)
SELECT
    bowler AS player,
    SUM(is_legal_ball) AS death_balls,
    SUM(bowler_runs_conceded) AS death_runs,
    SUM(is_bowler_wicket) AS death_wickets,
    ROUND(SUM(bowler_runs_conceded) / NULLIF(SUM(is_legal_ball) / 6.0, 0), 2) AS death_economy
FROM FACT_DELIVERY
WHERE is_super_over = 0
  AND over_num >= 15
GROUP BY bowler
HAVING SUM(is_legal_ball) >= 200
ORDER BY death_wickets DESC, death_economy ASC
FETCH FIRST 15 ROWS ONLY;
