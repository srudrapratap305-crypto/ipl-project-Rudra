-- ============================================================================
-- 07_views.sql : Analytical Oracle Views for BI & Dashboard Consumption
-- ============================================================================

-- View 1: Career Batting Statistics View
CREATE OR REPLACE VIEW VW_BATTING_STATS AS
WITH innings_cte AS (
    SELECT player, COUNT(DISTINCT match_id) AS innings_batted
    FROM (
        SELECT batter AS player, match_id FROM FACT_DELIVERY WHERE is_super_over = 0
        UNION
        SELECT non_striker AS player, match_id FROM FACT_DELIVERY WHERE is_super_over = 0
    )
    GROUP BY player
),
runs_cte AS (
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
outs_cte AS (
    SELECT player_dismissed AS player, COUNT(*) AS dismissals
    FROM FACT_DELIVERY
    WHERE is_super_over = 0 AND is_wicket = 1 AND dismissal_kind <> 'retired hurt'
    GROUP BY player_dismissed
)
SELECT
    i.player,
    i.innings_batted,
    NVL(o.dismissals, 0) AS dismissals,
    (i.innings_batted - NVL(o.dismissals, 0)) AS not_outs,
    NVL(r.total_runs, 0) AS total_runs,
    NVL(r.balls_faced, 0) AS balls_faced,
    ROUND(NVL(r.total_runs, 0) / NULLIF(NVL(o.dismissals, 0), 0), 2) AS batting_average,
    ROUND((NVL(r.total_runs, 0) * 100.0) / NULLIF(NVL(r.balls_faced, 0), 0), 2) AS strike_rate,
    NVL(r.fours, 0) AS fours,
    NVL(r.sixes, 0) AS sixes,
    RANK() OVER (ORDER BY NVL(r.total_runs, 0) DESC) AS runs_rank
FROM innings_cte i
LEFT JOIN runs_cte r ON i.player = r.player
LEFT JOIN outs_cte o ON i.player = o.player;

-- View 2: Career Bowling Statistics View
CREATE OR REPLACE VIEW VW_BOWLING_STATS AS
SELECT
    bowler AS player,
    COUNT(DISTINCT match_id) AS matches_bowled,
    SUM(is_legal_ball) AS legal_balls,
    SUM(bowler_runs_conceded) AS runs_conceded,
    SUM(is_bowler_wicket) AS wickets,
    ROUND(SUM(bowler_runs_conceded) / NULLIF(SUM(is_legal_ball) / 6.0, 0), 2) AS economy_rate,
    ROUND(SUM(bowler_runs_conceded) / NULLIF(SUM(is_bowler_wicket), 0), 2) AS bowling_average,
    ROUND(SUM(is_legal_ball) / NULLIF(SUM(is_bowler_wicket), 0), 2) AS bowling_strike_rate,
    RANK() OVER (ORDER BY SUM(is_bowler_wicket) DESC) AS wickets_rank,
    DENSE_RANK() OVER (ORDER BY SUM(is_bowler_wicket) DESC) AS wickets_dense_rank
FROM FACT_DELIVERY
WHERE is_super_over = 0
GROUP BY bowler;

-- View 3: Season-Wise Player Performance View
CREATE OR REPLACE VIEW VW_SEASON_PERFORMERS AS
SELECT
    m.season_year,
    f.batter AS player,
    SUM(f.batsman_runs) AS runs,
    SUM(f.is_ball_faced) AS balls_faced,
    ROUND((SUM(f.batsman_runs) * 100.0) / NULLIF(SUM(f.is_ball_faced), 0), 2) AS strike_rate,
    RANK() OVER (PARTITION BY m.season_year ORDER BY SUM(f.batsman_runs) DESC) AS season_runs_rank
FROM FACT_DELIVERY f
JOIN DIM_MATCH m ON f.match_id = m.match_id
WHERE f.is_super_over = 0
GROUP BY m.season_year, f.batter;

-- View 4: Unified Player Comparison View
CREATE OR REPLACE VIEW VW_PLAYER_COMPARISON AS
SELECT
    COALESCE(b.player, w.player) AS player,
    NVL(b.innings_batted, 0) AS innings_batted,
    NVL(b.not_outs, 0) AS not_outs,
    NVL(b.total_runs, 0) AS total_runs,
    b.batting_average,
    b.strike_rate,
    NVL(w.matches_bowled, 0) AS matches_bowled,
    NVL(w.wickets, 0) AS wickets,
    w.economy_rate,
    w.bowling_average
FROM VW_BATTING_STATS b
FULL OUTER JOIN VW_BOWLING_STATS w ON b.player = w.player;
