-- ============================================================================
-- 03_batting_queries.sql : Oracle SQL Batting Aggregates & Rankings
-- ============================================================================

-- Query 1: Career Batting Leaderboard (Top 25 Run Scorers with RANK & DENSE_RANK)
WITH player_innings AS (
    SELECT player, COUNT(DISTINCT match_id) AS innings_batted
    FROM (
        SELECT batter AS player, match_id FROM FACT_DELIVERY WHERE is_super_over = 0
        UNION
        SELECT non_striker AS player, match_id FROM FACT_DELIVERY WHERE is_super_over = 0
    )
    GROUP BY player
),
player_runs AS (
    SELECT
        batter AS player,
        SUM(batsman_runs) AS total_runs,
        SUM(is_ball_faced) AS balls_faced,
        SUM(CASE WHEN batsman_runs = 4 THEN 1 ELSE 0 END) AS fours,
        SUM(CASE WHEN batsman_runs = 6 THEN 1 ELSE 0 END) AS sixes
    FROM FACT_DELIVERY
    WHERE is_super_over = 0
    GROUP BY batter
),
player_dismissals AS (
    SELECT
        player_dismissed AS player,
        COUNT(*) AS dismissals
    FROM FACT_DELIVERY
    WHERE is_super_over = 0
      AND is_wicket = 1
      AND dismissal_kind <> 'retired hurt'
    GROUP BY player_dismissed
)
SELECT
    RANK() OVER (ORDER BY r.total_runs DESC) AS runs_rank,
    DENSE_RANK() OVER (ORDER BY r.total_runs DESC) AS runs_dense_rank,
    i.player,
    i.innings_batted,
    NVL(d.dismissals, 0) AS dismissals,
    (i.innings_batted - NVL(d.dismissals, 0)) AS not_outs,
    r.total_runs,
    r.balls_faced,
    ROUND(r.total_runs / NULLIF(NVL(d.dismissals, 0), 0), 2) AS batting_average,
    ROUND((r.total_runs * 100.0) / NULLIF(r.balls_faced, 0), 2) AS strike_rate,
    r.fours,
    r.sixes
FROM player_innings i
JOIN player_runs r ON i.player = r.player
LEFT JOIN player_dismissals d ON i.player = d.player
ORDER BY r.total_runs DESC, strike_rate DESC
FETCH FIRST 25 ROWS ONLY;

-- Query 2: Five-Player Official Verification Check (Kohli, Dhawan, Warner, Raina, Gayle + ABD)
SELECT
    batter AS player,
    SUM(batsman_runs) AS total_runs,
    SUM(is_ball_faced) AS balls_faced,
    ROUND((SUM(batsman_runs) * 100.0) / NULLIF(SUM(is_ball_faced), 0), 2) AS strike_rate
FROM FACT_DELIVERY
WHERE is_super_over = 0
  AND batter IN ('V Kohli', 'S Dhawan', 'DA Warner', 'SK Raina', 'CH Gayle', 'AB de Villiers')
GROUP BY batter
ORDER BY total_runs DESC;

-- Query 3: Not-Out Specialists (Minimum 30 Innings, Sorted by Not-Outs & Average)
WITH bat_summary AS (
    SELECT
        f.batter AS player,
        COUNT(DISTINCT f.match_id) AS innings,
        SUM(f.batsman_runs) AS runs,
        (SELECT COUNT(*) FROM FACT_DELIVERY d
         WHERE d.is_super_over = 0 AND d.is_wicket = 1
           AND d.dismissal_kind <> 'retired hurt'
           AND d.player_dismissed = f.batter) AS outs
    FROM FACT_DELIVERY f
    WHERE f.is_super_over = 0
    GROUP BY f.batter
)
SELECT
    player,
    innings,
    outs,
    (innings - outs) AS not_outs,
    runs,
    ROUND(runs / NULLIF(outs, 0), 2) AS batting_average
FROM bat_summary
WHERE innings >= 30
ORDER BY not_outs DESC, batting_average DESC
FETCH FIRST 15 ROWS ONLY;
