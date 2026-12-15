# Power BI Data Model & 4-Page Dashboard Design Guide

## 1. Star-Schema Relationships
- **Fact Table**: `FACT_DELIVERY` (260,920 rows; `data/processed/cleaned_deliveries.csv`)
- **Dimension Tables**:
  - `DIM_MATCH` (`cleaned_matches.csv`) 1:N `FACT_DELIVERY` on `match_id`
  - `DIM_PLAYER` (`player_comparison.csv`) 1:N `FACT_DELIVERY` (Active: `batter`, Inactive: `bowler`, `player_dismissed` activated via `USERELATIONSHIP`)
  - `DIM_TEAM` (`team1`/`team2` distinct) 1:N `FACT_DELIVERY` on `batting_team`
  - `DIM_VENUE` (`venue`, `city`) 1:N `DIM_MATCH` on `venue`

## 2. Four-Page Report Architecture
1. **Page 1 — Executive Overview**: KPI cards (Matches, Runs, Bowler Wickets, Boundaries, Strike Rate), Season & Franchise slicers, Top 10 Run Scorers, Top 10 Wicket Takers, Season Run-Rate trend.
2. **Page 2 — Player Batting & Bowling Cards**: Player slicer (`731` players), Batting Card (Runs, Avg, SR, Not-Outs, 50s/100s), Bowling Card (Wickets, Economy, Best Figures), Match-Phase breakdown (Powerplay, Middle, Death).
3. **Page 3 — Season Leaders (Orange & Purple Cap)**: Season matrix with `RANKX()` rankings preserving tied positions (`SP Narine` & `R Ashwin` both Rank 5).
4. **Page 4 — Player Comparison (`Compare_Player_A` vs `Compare_Player_B`)**: Disconnected parameter tables for side-by-side KPI comparison, season trajectory overlay, and head-to-head matchup matrix.

> Note: A live, cross-platform interactive equivalent of all 4 pages (plus automated validation audit) is deployed directly in `app.py` via Streamlit.
