"""Automated data quality, conservation, edge-case, and official stats validation."""

from pathlib import Path
import sqlite3
import pandas as pd


FIVE_PLAYER_OFFICIAL = [
    {
        "player_display": "Virat Kohli",
        "dataset_name": "V Kohli",
        "seasons": "2008-2024",
        "official_runs": 8004,
        "official_avg": 38.67,
        "official_sr": 131.97,
    },
    {
        "player_display": "Shikhar Dhawan",
        "dataset_name": "S Dhawan",
        "seasons": "2008-2024",
        "official_runs": 6769,
        "official_avg": 35.26,
        "official_sr": 127.14,
    },
    {
        "player_display": "David Warner",
        "dataset_name": "DA Warner",
        "seasons": "2009-2024",
        "official_runs": 6565,
        "official_avg": 40.52,
        "official_sr": 139.77,
    },
    {
        "player_display": "Suresh Raina",
        "dataset_name": "SK Raina",
        "seasons": "2008-2021",
        "official_runs": 5528,
        "official_avg": 32.52,
        "official_sr": 136.73,
    },
    {
        "player_display": "Chris Gayle",
        "dataset_name": "CH Gayle",
        "seasons": "2009-2021",
        "official_runs": 4965,
        "official_avg": 39.72,
        "official_sr": 148.96,
    },
    {
        "player_display": "AB de Villiers",
        "dataset_name": "AB de Villiers",
        "seasons": "2008-2021",
        "official_runs": 5162,
        "official_avg": 39.71,
        "official_sr": 151.69,
    },
]


def _check_sqlite_parity(
    cleaned_matches: pd.DataFrame,
    cleaned_deliveries: pd.DataFrame,
    batting: pd.DataFrame,
    bowling: pd.DataFrame,
) -> tuple[bool, str]:
    """Cross-verify SQL ranking and aggregation logic in an in-memory SQLite engine."""
    conn = sqlite3.connect(":memory:")
    cleaned_matches.to_sql("matches", conn, index=False)
    cleaned_deliveries.to_sql("deliveries", conn, index=False)

    sql_bat = pd.read_sql_query(
        """
        SELECT batter AS player, SUM(batsman_runs) AS runs
        FROM deliveries
        WHERE is_super_over = 0
        GROUP BY batter
        ORDER BY runs DESC
        LIMIT 5
        """,
        conn,
    )
    py_bat = batting[["player", "total_runs"]].head(5).reset_index(drop=True)
    bat_match = (
        list(sql_bat["player"]) == list(py_bat["player"])
        and list(sql_bat["runs"]) == list(py_bat["total_runs"])
    )

    sql_bowl = pd.read_sql_query(
        """
        SELECT bowler AS player, SUM(is_bowler_wicket) AS wickets,
               RANK() OVER (ORDER BY SUM(is_bowler_wicket) DESC) AS w_rank
        FROM deliveries
        WHERE is_super_over = 0
        GROUP BY bowler
        ORDER BY wickets DESC, bowler ASC
        LIMIT 10
        """,
        conn,
    )
    narine_rank = int(sql_bowl.loc[sql_bowl["player"] == "SP Narine", "w_rank"].iloc[0])
    ashwin_rank = int(sql_bowl.loc[sql_bowl["player"] == "R Ashwin", "w_rank"].iloc[0])
    conn.close()

    ok = bat_match and narine_rank == 5 and ashwin_rank == 5
    return ok, f"SQL top-5 match={bat_match}; Narine rank={narine_rank}, Ashwin rank={ashwin_rank}"


def run_validation(
    cleaned_matches: pd.DataFrame,
    cleaned_deliveries: pd.DataFrame,
    aggs: dict[str, pd.DataFrame],
    validation_dir: Path,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Execute 10 automated checks and 5-player (+bonus 6th) official verification."""
    validation_dir.mkdir(parents=True, exist_ok=True)
    batting = aggs["batting"]
    bowling = aggs["bowling"]
    season = aggs["season"]
    comparison = aggs["comparison"]

    main = cleaned_deliveries[cleaned_deliveries["is_super_over"] == 0]

    # 1. Referential integrity
    orphan_count = int((~cleaned_deliveries["match_id"].isin(cleaned_matches["id"])).sum())
    # 2. Runs conservation
    del_runs = int(main["batsman_runs"].sum())
    bat_runs = int(batting["total_runs"].sum())
    sea_runs = int(season["runs"].sum())
    cmp_runs = int(comparison["total_runs"].sum())
    # 3. Bowler wickets conservation
    del_wkts = int(main["is_bowler_wicket"].sum())
    bowl_wkts = int(bowling["wickets"].sum())
    cmp_wkts = int(comparison["wickets"].sum())
    # 4. Zero-dismissal batters handled as NaN
    zero_dis = batting[batting["dismissals"] == 0]
    zero_dis_nan = bool(zero_dis["batting_average"].isna().all())
    # 5. Tied bowling rank
    narine_rank = int(bowling.loc[bowling["player"] == "SP Narine", "wickets_rank"].iloc[0])
    ashwin_rank = int(bowling.loc[bowling["player"] == "R Ashwin", "wickets_rank"].iloc[0])
    # 6. Kohli Super Over exclusion
    kohli_runs = int(batting.loc[batting["player"] == "V Kohli", "total_runs"].iloc[0])
    # 7. MS Dhoni not-outs
    dhoni_row = batting.loc[batting["player"] == "MS Dhoni"].iloc[0]
    # 8. Unique player standardization
    unique_players = len(comparison)
    # 9. Missing city & extras_type resolved
    null_city = int(cleaned_matches["city"].isna().sum())
    null_extras = int(cleaned_deliveries["extras_type"].isna().sum())
    # 10. SQLite parity
    sqlite_ok, sqlite_note = _check_sqlite_parity(
        cleaned_matches, cleaned_deliveries, batting, bowling
    )

    checks = [
        ("CHK-01", "Referential Integrity (0 orphan deliveries)", orphan_count == 0, f"orphan_count={orphan_count}"),
        (
            "CHK-02",
            "Batsman Runs Conservation Across All Tables",
            del_runs == bat_runs == sea_runs == cmp_runs,
            f"deliveries={del_runs}, batting={bat_runs}, season={sea_runs}, comparison={cmp_runs}",
        ),
        (
            "CHK-03",
            "Bowler Wickets Conservation Across Tables",
            del_wkts == bowl_wkts == cmp_wkts,
            f"deliveries={del_wkts}, bowling={bowl_wkts}, comparison={cmp_wkts}",
        ),
        (
            "CHK-04",
            "Zero-Dismissal Batters Safe NaN Average",
            zero_dis_nan and len(zero_dis) > 0,
            f"zero_dismissal_players={len(zero_dis)}, all_nan={zero_dis_nan}",
        ),
        (
            "CHK-05",
            "Tied Bowling Rank Preserved (Narine & Ashwin)",
            narine_rank == 5 and ashwin_rank == 5,
            f"SP Narine rank={narine_rank}, R Ashwin rank={ashwin_rank}",
        ),
        (
            "CHK-06",
            "Super Over Exclusion (Virat Kohli = 8,004)",
            kohli_runs == 8004,
            f"V Kohli runs={kohli_runs}",
        ),
        (
            "CHK-07",
            "Not-Out Innings Rule (MS Dhoni 95 NO, 39.13 Avg)",
            int(dhoni_row["not_outs"]) == 95 and round(float(dhoni_row["batting_average"]), 2) == 39.13,
            f"MS Dhoni not_outs={int(dhoni_row['not_outs'])}, avg={dhoni_row['batting_average']}",
        ),
        (
            "CHK-08",
            "Player Standardization (NA Saini -> Navdeep Saini)",
            unique_players == 731 and "NA Saini" not in set(comparison["player"]),
            f"unique_players={unique_players}",
        ),
        (
            "CHK-09",
            "Deterministic Missing City & Extras Resolution",
            null_city == 0 and null_extras == 0,
            f"null_city={null_city}, null_extras_type={null_extras}",
        ),
        ("CHK-10", "SQLite SQL Aggregation & RANK() Parity", sqlite_ok, sqlite_note),
    ]

    val_df = pd.DataFrame(checks, columns=["check_id", "check_name", "passed", "details"])
    val_df["status"] = val_df["passed"].map({True: "PASS", False: "FAIL"})
    val_df.to_csv(validation_dir / "validation_results.csv", index=False)

    # Five-player (+ bonus 6th) verification table
    five_rows = []
    for ref in FIVE_PLAYER_OFFICIAL:
        row = batting.loc[batting["player"] == ref["dataset_name"]].iloc[0]
        calc_runs = int(row["total_runs"])
        calc_avg = round(float(row["batting_average"]), 2)
        calc_sr = round(float(row["strike_rate"]), 2)
        five_rows.append(
            {
                "player_display": ref["player_display"],
                "dataset_name": ref["dataset_name"],
                "seasons": ref["seasons"],
                "innings": int(row["innings_batted"]),
                "not_outs": int(row["not_outs"]),
                "dismissals": int(row["dismissals"]),
                "balls_faced": int(row["balls_faced"]),
                "calc_runs": calc_runs,
                "official_runs": ref["official_runs"],
                "runs_diff": calc_runs - ref["official_runs"],
                "calc_avg": calc_avg,
                "official_avg": ref["official_avg"],
                "avg_diff": round(calc_avg - ref["official_avg"], 2),
                "calc_sr": calc_sr,
                "official_sr": ref["official_sr"],
                "sr_diff": round(calc_sr - ref["official_sr"], 2),
                "status": (
                    "Verified Exact"
                    if calc_runs == ref["official_runs"]
                    and calc_avg == ref["official_avg"]
                    and calc_sr == ref["official_sr"]
                    else "Discrepancy"
                ),
            }
        )

    five_df = pd.DataFrame(five_rows)
    five_df.to_csv(validation_dir / "five_player_verification.csv", index=False)
    return val_df, five_df
