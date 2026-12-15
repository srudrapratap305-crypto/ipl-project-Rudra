-- ============================================================================
-- 06_comparison_queries.sql : Player Comparison & Head-to-Head Queries
-- ============================================================================

-- Query 9: Side-by-Side Player Comparison (Compare Player A vs Player B)
SELECT
    player,
    innings_batted,
    not_outs,
    total_runs,
    batting_average,
    strike_rate,
    wickets,
    economy_rate
FROM VW_PLAYER_COMPARISON
WHERE player IN ('V Kohli', 'RG Sharma');

-- Query 10: Batter vs Bowler Head-to-Head Matchup Matrix
SELECT
    batter,
    bowler,
    COUNT(*) AS deliveries_faced,
    SUM(is_ball_faced) AS balls_faced,
    SUM(batsman_runs) AS runs_scored,
    SUM(CASE WHEN batsman_runs = 4 THEN 1 ELSE 0 END) AS fours,
    SUM(CASE WHEN batsman_runs = 6 THEN 1 ELSE 0 END) AS sixes,
    SUM(CASE WHEN is_bowler_wicket = 1 AND player_dismissed = batter THEN 1 ELSE 0 END) AS dismissals,
    ROUND((SUM(batsman_runs) * 100.0) / NULLIF(SUM(is_ball_faced), 0), 2) AS matchup_strike_rate
FROM FACT_DELIVERY
WHERE is_super_over = 0
  AND batter IN ('V Kohli', 'RG Sharma', 'MS Dhoni')
  AND bowler IN ('JJ Bumrah', 'SP Narine', 'R Ashwin', 'YS Chahal')
GROUP BY batter, bowler
HAVING SUM(is_ball_faced) >= 10
ORDER BY batter, runs_scored DESC;
