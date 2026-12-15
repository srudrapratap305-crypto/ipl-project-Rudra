# Problem Statement & KPI Definitions

## 1. Problem Statement
Cricket analysts, franchise scouts, and fans need an auditable, interactive analytics platform to evaluate IPL player performance across 17 seasons (2008–2024). Raw ball-by-ball match logs contain franchise renames, duplicate stadium names, missing city labels, Super Over deliveries mixed with main-innings records, and non-striker dismissal edge cases. Without rigorous data engineering and official BCCI/IPL statistical rules, batting averages, strike rates, and bowling rankings are frequently miscomputed.

This project delivers an end-to-end **IPL Player Performance Dashboard** combining reproducible Python ETL, an Oracle SQL Star Schema with tie-aware window rankings, Power BI semantic assets, and a live deployable **Streamlit** web application.

## 2. Official KPI Definitions (BCCI / IPL Standard)

| KPI | Mathematical / Business Formula | Edge-Case Handling |
|---|---|---|
| **Total Runs** | $\sum \text{batsman\_runs}$ where `is_super_over = 0` | Excludes Super Over innings (`inning > 2`) and extras |
| **Innings Batted** | Count of distinct `match_id` where player appeared as `batter` or `non_striker` (`is_super_over = 0`) | Captures innings at the crease, including non-striker appearances |
| **Dismissals** | Count of wickets where `player_dismissed = player` and `dismissal_kind != 'retired hurt'` | Groups by `player_dismissed` to credit 533 non-striker run-outs accurately |
| **Not-Out Innings** | $\text{Innings Batted} - \text{Dismissals}$ | E.g., MS Dhoni: $229 - 134 = 95$ not-outs |
| **Batting Average** | $\text{Total Runs} / \text{Dismissals}$ | Returns `NULL` / `NaN` when `Dismissals = 0` (48 players) |
| **Legal Balls Faced (Batting)** | Count of deliveries where `is_super_over = 0` and `extras_type != 'wides'` | Includes legal deliveries and no-balls; excludes wides |
| **Batting Strike Rate** | $(\text{Total Runs} / \text{Legal Balls Faced}) \times 100$ | Rounded to 2 decimal places |
| **Bowler Wickets** | Count of wickets where `dismissal_kind IN ('caught','bowled','lbw','stumped','caught and bowled','hit wicket')` | Excludes `run out`, `retired hurt`, `retired out`, `obstructing the field` |
| **Bowler Runs Conceded** | `total_runs` minus `byes`, `legbyes`, `penalty`, and extra byes off `noballs` | No-balls with `extra_runs > 1` charge `batsman_runs + 1` |
| **Bowling Economy Rate** | $\text{Bowler Runs Conceded} / (\text{Legal Bowling Balls} / 6)$ | Legal bowling balls exclude both `wides` and `noballs` |
| **Tied Rankings** | `RANK() OVER (ORDER BY metric DESC)` & `DENSE_RANK()` | Preserves ties (e.g., `SP Narine` & `R Ashwin` both Rank 5 at 180 wickets) |
