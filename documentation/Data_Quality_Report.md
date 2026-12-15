# Data Quality Report

**Project Owner:** Rudra Pratap Singh (Roll No: `2500321530162`)  
**Repository:** https://github.com/srudrapratap305-crypto/ipl-project-Rudra.git

## 1. Executive Summary
An end-to-end audit was executed on the Kaggle IPL Complete Dataset (`patrickb1912/ipl-complete-dataset-20082020`, updated through May 26, 2024; source: Cricsheet). All **1,095 matches** and **260,920 deliveries** passed referential integrity and arithmetic conservation checks and were preserved non-destructively in `data/processed/`.

## 2. Before-and-After Cleaning Metrics

| Quality Metric | Raw (`data/raw/`) | Cleaned (`data/processed/`) | Resolution / Notes |
|---|---:|---:|---|
| Matches Row Count | 1,095 | 1,095 | 0 rows dropped; all matches preserved |
| Deliveries Row Count | 260,920 | 260,920 | 0 rows dropped; surrogate `delivery_id` added |
| Exact Duplicate Matches | 0 | 0 | Verified via `id` uniqueness checks |
| Orphan Deliveries | 0 | 0 | 100% referential integrity (`match_id`) |
| Missing `city` Values | 51 | 0 | Deterministic venue map (33 Dubai, 18 Sharjah) |
| Missing `winner` / `player_of_match` | 5 / 5 | 0 / 0 | Filled with `'No Result'` / `'Not Awarded'` |
| Missing `method` Values | 1,074 | 0 | Filled with `'Normal'` (21 matches used `'D/L'`) |
| Null `extras_type` Values | 246,795 | 0 | Filled with `'none'` to prevent SQL `<> 'wides'` null traps |
| Unique Venue Names | 58 | 37 | Consolidated city-suffix & renamed duplicates |
| Unique Team Names | 19 | 15 | Standardized franchise renames (DD->DC, KXIP->PK, RCB->RCB Bengaluru, RPSG spelling) |
| Unique Players | 732 | 731 | Merged confirmed duplicate `NA Saini` -> `Navdeep Saini` |

## 3. Detailed Anomaly & Edge-Case Audit
- **Intentional Nulls Retained**: `result_margin` (19 nulls: 14 tied Super Over matches, 5 no-result games), `target_runs` & `target_overs` (3 nulls: 1st-innings rain abandonments), and `player_dismissed` / `dismissal_kind` / `fielder` on non-wicket deliveries.
- **Short-Over Ball Data (4 Mid-Innings Overs)**: Matches `335987` (Inning 1, Over 7), `336015` (Inning 2, Over 14), `501202` (Inning 1, Over 5), and `501255` (Inning 2, Over 9) contain 5 legal balls instead of 6 due to historical umpiring/scoring miscounts. Retained unmodified.
- **Super Over Exclusion**: 161 deliveries (`inning > 2`) flagged (`is_super_over = 1`) and excluded from career and season aggregations.
- **Wicket Classification**: Out of 12,950 total wicket events (12,923 in main innings), run-outs, retired hurt, retired out, and obstructing the field are excluded from bowler wickets, yielding **11,795** main-innings bowler wickets.
- **No-Ball Extras**: 16 no-balls had `extra_runs > 1`; `bowler_runs_conceded` charges `batsman_runs + 1`.

## 4. Final Automated Validation (`python/validation.py`)
All **10/10** automated checks in `data/validation/validation_results.csv` passed (`PASS`).
