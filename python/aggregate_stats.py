"""Compute career batting, bowling, season-wise, and player comparison datasets."""

from pathlib import Path
import numpy as np
import pandas as pd


def compute_batting_statistics(
    deliveries: pd.DataFrame, matches: pd.DataFrame
) -> pd.DataFrame:
    """Compute official BCCI-aligned career batting statistics (excluding Super Overs)."""
    main = deliveries[deliveries["is_super_over"] == 0].merge(
        matches[["id", "season_year"]], left_on="match_id", right_on="id", how="left"
    )

    # Matches/innings batted: distinct main-innings matches where player appeared at crease
    appearances = pd.concat(
        [
            main[["batter", "match_id", "season_year"]].rename(columns={"batter": "player"}),
            main[["non_striker", "match_id", "season_year"]].rename(
                columns={"non_striker": "player"}
            ),
        ],
        ignore_index=True,
    ).drop_duplicates()

    innings_df = appearances.groupby("player", as_index=False).agg(
        innings_batted=("match_id", "nunique"),
        first_season=("season_year", "min"),
        last_season=("season_year", "max"),
    )

    # Batting runs, balls faced, boundaries, dots
    bat_agg = main.groupby("batter", as_index=False).agg(
        total_runs=("batsman_runs", "sum"),
        balls_faced=("is_ball_faced", "sum"),
        fours=("batsman_runs", lambda s: int((s == 4).sum())),
        sixes=("batsman_runs", lambda s: int((s == 6).sum())),
        dot_balls_faced=(
            "batsman_runs",
            lambda s: int(((s == 0) & (main.loc[s.index, "is_ball_faced"] == 1)).sum()),
        ),
    )
    bat_agg = bat_agg.rename(columns={"batter": "player"})

    # Innings-level scores for high score, 50s, 100s
    match_scores = (
        main.groupby(["batter", "match_id"], as_index=False)["batsman_runs"]
        .sum()
        .rename(columns={"batter": "player", "batsman_runs": "innings_runs"})
    )
    milestones = match_scores.groupby("player", as_index=False).agg(
        highest_score=("innings_runs", "max"),
        fifties=("innings_runs", lambda s: int(((s >= 50) & (s < 100)).sum())),
        hundreds=("innings_runs", lambda s: int((s >= 100).sum())),
    )

    # Dismissals (grouped on player_dismissed, excluding retired hurt)
    dismissals = (
        main[(main["is_wicket"] == 1) & (main["dismissal_kind"] != "retired hurt")]
        .groupby("player_dismissed", as_index=False)
        .size()
        .rename(columns={"player_dismissed": "player", "size": "dismissals"})
    )

    # Primary batting team (most frequent team)
    primary_team = (
        main.groupby(["batter", "batting_team"])
        .size()
        .reset_index(name="cnt")
        .sort_values(["batter", "cnt"], ascending=[True, False])
        .drop_duplicates("batter")
        .rename(columns={"batter": "player", "batting_team": "primary_team"})[
            ["player", "primary_team"]
        ]
    )

    stats = (
        innings_df.merge(bat_agg, on="player", how="left")
        .merge(milestones, on="player", how="left")
        .merge(dismissals, on="player", how="left")
        .merge(primary_team, on="player", how="left")
    )

    fill_zero_cols = [
        "total_runs",
        "balls_faced",
        "fours",
        "sixes",
        "dot_balls_faced",
        "highest_score",
        "fifties",
        "hundreds",
        "dismissals",
    ]
    for col in fill_zero_cols:
        stats[col] = stats[col].fillna(0).astype(int)

    stats["not_outs"] = (stats["innings_batted"] - stats["dismissals"]).clip(lower=0)
    stats["batting_average"] = np.where(
        stats["dismissals"] > 0,
        (stats["total_runs"] / stats["dismissals"]).round(2),
        np.nan,
    )
    stats["strike_rate"] = np.where(
        stats["balls_faced"] > 0,
        (stats["total_runs"] / stats["balls_faced"] * 100).round(2),
        np.nan,
    )
    stats["boundary_pct"] = np.where(
        stats["total_runs"] > 0,
        ((stats["fours"] * 4 + stats["sixes"] * 6) / stats["total_runs"] * 100).round(2),
        0.0,
    )

    stats = stats.sort_values(
        ["total_runs", "strike_rate", "player"], ascending=[False, False, True]
    ).reset_index(drop=True)
    stats["runs_rank"] = stats["total_runs"].rank(method="min", ascending=False).astype(int)
    stats["runs_dense_rank"] = (
        stats["total_runs"].rank(method="dense", ascending=False).astype(int)
    )
    return stats


def compute_bowling_statistics(
    deliveries: pd.DataFrame, matches: pd.DataFrame
) -> pd.DataFrame:
    """Compute official career bowling statistics (excluding Super Overs)."""
    main = deliveries[deliveries["is_super_over"] == 0].merge(
        matches[["id", "season_year"]], left_on="match_id", right_on="id", how="left"
    )

    bowl = main.groupby("bowler", as_index=False).agg(
        matches_bowled=("match_id", "nunique"),
        total_deliveries=("delivery_id", "count"),
        legal_balls=("is_legal_ball", "sum"),
        runs_conceded=("bowler_runs_conceded", "sum"),
        wickets=("is_bowler_wicket", "sum"),
        dot_balls=("total_runs", lambda s: int((s == 0).sum())),
        wides=("extras_type", lambda s: int((s == "wides").sum())),
        noballs=("extras_type", lambda s: int((s == "noballs").sum())),
        first_season=("season_year", "min"),
        last_season=("season_year", "max"),
    )
    bowl = bowl.rename(columns={"bowler": "player"})

    # Best bowling figures per match (most wickets, fewest runs)
    match_figs = main.groupby(["bowler", "match_id"], as_index=False).agg(
        m_wkts=("is_bowler_wicket", "sum"),
        m_runs=("bowler_runs_conceded", "sum"),
    )
    match_figs = match_figs.sort_values(
        ["bowler", "m_wkts", "m_runs"], ascending=[True, False, True]
    )
    best_figs = match_figs.drop_duplicates("bowler").copy()
    best_figs["best_bowling"] = (
        best_figs["m_wkts"].astype(int).astype(str)
        + "/"
        + best_figs["m_runs"].astype(int).astype(str)
    )
    hauls = match_figs.groupby("bowler", as_index=False).agg(
        four_wickets=("m_wkts", lambda s: int((s >= 4).sum())),
        five_wickets=("m_wkts", lambda s: int((s >= 5).sum())),
    )

    primary_team = (
        main.groupby(["bowler", "bowling_team"])
        .size()
        .reset_index(name="cnt")
        .sort_values(["bowler", "cnt"], ascending=[True, False])
        .drop_duplicates("bowler")
        .rename(columns={"bowler": "player", "bowling_team": "primary_team"})[
            ["player", "primary_team"]
        ]
    )

    bowl = (
        bowl.merge(
            best_figs[["bowler", "best_bowling"]].rename(columns={"bowler": "player"}),
            on="player",
            how="left",
        )
        .merge(hauls.rename(columns={"bowler": "player"}), on="player", how="left")
        .merge(primary_team, on="player", how="left")
    )

    bowl["overs_bowled"] = (
        (bowl["legal_balls"] // 6).astype(int).astype(str)
        + "."
        + (bowl["legal_balls"] % 6).astype(int).astype(str)
    )
    bowl["economy_rate"] = np.where(
        bowl["legal_balls"] > 0,
        (bowl["runs_conceded"] / (bowl["legal_balls"] / 6.0)).round(2),
        np.nan,
    )
    bowl["bowling_average"] = np.where(
        bowl["wickets"] > 0,
        (bowl["runs_conceded"] / bowl["wickets"]).round(2),
        np.nan,
    )
    bowl["bowling_strike_rate"] = np.where(
        bowl["wickets"] > 0,
        (bowl["legal_balls"] / bowl["wickets"]).round(2),
        np.nan,
    )

    bowl = bowl.sort_values(
        ["wickets", "economy_rate", "player"], ascending=[False, True, True]
    ).reset_index(drop=True)
    bowl["wickets_rank"] = bowl["wickets"].rank(method="min", ascending=False).astype(int)
    bowl["wickets_dense_rank"] = (
        bowl["wickets"].rank(method="dense", ascending=False).astype(int)
    )
    return bowl


def compute_season_statistics(
    deliveries: pd.DataFrame, matches: pd.DataFrame
) -> pd.DataFrame:
    """Compute per-season player batting and bowling statistics (excluding Super Overs)."""
    main = deliveries[deliveries["is_super_over"] == 0].merge(
        matches[["id", "season_year"]], left_on="match_id", right_on="id", how="left"
    )

    # Batting per season
    bat_season = main.groupby(["season_year", "batter"], as_index=False).agg(
        batting_matches=("match_id", "nunique"),
        runs=("batsman_runs", "sum"),
        balls_faced=("is_ball_faced", "sum"),
        fours=("batsman_runs", lambda s: int((s == 4).sum())),
        sixes=("batsman_runs", lambda s: int((s == 6).sum())),
    ).rename(columns={"batter": "player"})

    outs_season = (
        main[(main["is_wicket"] == 1) & (main["dismissal_kind"] != "retired hurt")]
        .groupby(["season_year", "player_dismissed"], as_index=False)
        .size()
        .rename(columns={"player_dismissed": "player", "size": "dismissals"})
    )

    bat_team_season = (
        main.groupby(["season_year", "batter", "batting_team"])
        .size()
        .reset_index(name="cnt")
        .sort_values(["season_year", "batter", "cnt"], ascending=[True, True, False])
        .drop_duplicates(["season_year", "batter"])
        .rename(columns={"batter": "player", "batting_team": "team"})[
            ["season_year", "player", "team"]
        ]
    )

    # Bowling per season
    bowl_season = main.groupby(["season_year", "bowler"], as_index=False).agg(
        bowling_matches=("match_id", "nunique"),
        legal_balls=("is_legal_ball", "sum"),
        runs_conceded=("bowler_runs_conceded", "sum"),
        wickets=("is_bowler_wicket", "sum"),
    ).rename(columns={"bowler": "player"})

    bowl_team_season = (
        main.groupby(["season_year", "bowler", "bowling_team"])
        .size()
        .reset_index(name="cnt")
        .sort_values(["season_year", "bowler", "cnt"], ascending=[True, True, False])
        .drop_duplicates(["season_year", "bowler"])
        .rename(columns={"bowler": "player", "bowling_team": "bowl_team"})[
            ["season_year", "player", "bowl_team"]
        ]
    )

    merged = (
        bat_season.merge(outs_season, on=["season_year", "player"], how="outer")
        .merge(bowl_season, on=["season_year", "player"], how="outer")
        .merge(bat_team_season, on=["season_year", "player"], how="left")
        .merge(bowl_team_season, on=["season_year", "player"], how="left")
    )
    merged["team"] = merged["team"].fillna(merged["bowl_team"]).fillna("Unknown")
    merged = merged.drop(columns=["bowl_team"])

    int_cols = [
        "batting_matches",
        "runs",
        "balls_faced",
        "fours",
        "sixes",
        "dismissals",
        "bowling_matches",
        "legal_balls",
        "runs_conceded",
        "wickets",
    ]
    for col in int_cols:
        merged[col] = merged[col].fillna(0).astype(int)

    merged["batting_average"] = np.where(
        merged["dismissals"] > 0, (merged["runs"] / merged["dismissals"]).round(2), np.nan
    )
    merged["strike_rate"] = np.where(
        merged["balls_faced"] > 0,
        (merged["runs"] / merged["balls_faced"] * 100).round(2),
        np.nan,
    )
    merged["economy_rate"] = np.where(
        merged["legal_balls"] > 0,
        (merged["runs_conceded"] / (merged["legal_balls"] / 6.0)).round(2),
        np.nan,
    )
    merged["season_runs_rank"] = (
        merged.groupby("season_year")["runs"].rank(method="min", ascending=False).astype(int)
    )
    merged["season_wickets_rank"] = (
        merged.groupby("season_year")["wickets"].rank(method="min", ascending=False).astype(int)
    )
    return merged.sort_values(
        ["season_year", "runs", "wickets"], ascending=[False, False, False]
    ).reset_index(drop=True)


def compute_player_comparison(
    batting: pd.DataFrame, bowling: pd.DataFrame, deliveries: pd.DataFrame
) -> pd.DataFrame:
    """Create unified 731-player profile table for head-to-head comparison."""
    main = deliveries[deliveries["is_super_over"] == 0]
    all_players = sorted(
        set(main["batter"])
        | set(main["bowler"])
        | set(main["non_striker"])
        | set(main["player_dismissed"].dropna())
    )
    base = pd.DataFrame({"player": all_players})

    bat_cols = [
        "player",
        "primary_team",
        "first_season",
        "last_season",
        "innings_batted",
        "not_outs",
        "dismissals",
        "total_runs",
        "balls_faced",
        "highest_score",
        "fifties",
        "hundreds",
        "fours",
        "sixes",
        "batting_average",
        "strike_rate",
        "runs_rank",
    ]
    bowl_cols = [
        "player",
        "primary_team",
        "first_season",
        "last_season",
        "matches_bowled",
        "legal_balls",
        "overs_bowled",
        "runs_conceded",
        "wickets",
        "best_bowling",
        "four_wickets",
        "five_wickets",
        "economy_rate",
        "bowling_average",
        "bowling_strike_rate",
        "wickets_rank",
    ]

    comp = base.merge(batting[bat_cols], on="player", how="left").merge(
        bowling[bowl_cols], on="player", how="left", suffixes=("_bat", "_bowl")
    )

    comp["primary_team"] = comp["primary_team_bat"].fillna(comp["primary_team_bowl"])
    comp["first_season"] = comp[["first_season_bat", "first_season_bowl"]].min(axis=1).astype(int)
    comp["last_season"] = comp[["last_season_bat", "last_season_bowl"]].max(axis=1).astype(int)
    comp = comp.drop(
        columns=["primary_team_bat", "primary_team_bowl", "first_season_bat", "first_season_bowl", "last_season_bat", "last_season_bowl"]
    )

    zero_int = [
        "innings_batted",
        "not_outs",
        "dismissals",
        "total_runs",
        "balls_faced",
        "highest_score",
        "fifties",
        "hundreds",
        "fours",
        "sixes",
        "matches_bowled",
        "legal_balls",
        "runs_conceded",
        "wickets",
        "four_wickets",
        "five_wickets",
    ]
    for col in zero_int:
        comp[col] = comp[col].fillna(0).astype(int)

    comp["overs_bowled"] = comp["overs_bowled"].fillna("0.0")
    comp["best_bowling"] = comp["best_bowling"].fillna("0/0")
    comp["role_tag"] = np.where(
        (comp["total_runs"] >= 500) & (comp["wickets"] >= 30),
        "All-Rounder",
        np.where(comp["wickets"] >= 20, "Bowler", "Batter"),
    )

    return comp.sort_values(
        ["total_runs", "wickets", "player"], ascending=[False, False, True]
    ).reset_index(drop=True)


def run_aggregations(
    cleaned_matches: pd.DataFrame,
    cleaned_deliveries: pd.DataFrame,
    processed_dir: Path,
) -> dict[str, pd.DataFrame]:
    """Generate and persist all analytical CSV tables."""
    batting = compute_batting_statistics(cleaned_deliveries, cleaned_matches)
    bowling = compute_bowling_statistics(cleaned_deliveries, cleaned_matches)
    season = compute_season_statistics(cleaned_deliveries, cleaned_matches)
    comparison = compute_player_comparison(batting, bowling, cleaned_deliveries)

    batting.to_csv(processed_dir / "batting_statistics.csv", index=False)
    bowling.to_csv(processed_dir / "bowling_statistics.csv", index=False)
    season.to_csv(processed_dir / "season_statistics.csv", index=False)
    comparison.to_csv(processed_dir / "player_comparison.csv", index=False)

    return {
        "batting": batting,
        "bowling": bowling,
        "season": season,
        "comparison": comparison,
    }
