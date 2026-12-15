"""Pytest suite verifying data cleaning, edge cases, and official IPL stats."""

from pathlib import Path
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
PROCESSED = ROOT / "data" / "processed"
VALIDATION = ROOT / "data" / "validation"


def test_processed_files_exist():
    expected = [
        "cleaned_matches.csv",
        "cleaned_deliveries.csv",
        "batting_statistics.csv",
        "bowling_statistics.csv",
        "season_statistics.csv",
        "player_comparison.csv",
    ]
    for fname in expected:
        assert (PROCESSED / fname).exists(), f"Missing {fname}"


def test_validation_results_all_pass():
    df = pd.read_csv(VALIDATION / "validation_results.csv")
    assert len(df) == 10
    assert df["passed"].all(), f"Failed checks:\n{df[~df['passed']]}"


def test_five_player_official_verification():
    df = pd.read_csv(VALIDATION / "five_player_verification.csv")
    assert (df["status"] == "Verified Exact").all()
    kohli = df.loc[df["dataset_name"] == "V Kohli"].iloc[0]
    assert int(kohli["calc_runs"]) == 8004
    assert float(kohli["calc_avg"]) == 38.67
    assert float(kohli["calc_sr"]) == 131.97


def test_edge_cases_not_outs_and_ties():
    bat = pd.read_csv(PROCESSED / "batting_statistics.csv")
    bowl = pd.read_csv(PROCESSED / "bowling_statistics.csv")

    # MS Dhoni not-outs
    dhoni = bat.loc[bat["player"] == "MS Dhoni"].iloc[0]
    assert int(dhoni["not_outs"]) == 95
    assert round(float(dhoni["batting_average"]), 2) == 39.13

    # Zero-dismissal batters have NaN batting_average
    zero_dis = bat[bat["dismissals"] == 0]
    assert len(zero_dis) == 48
    assert zero_dis["batting_average"].isna().all()

    # Tied bowling rank (SP Narine & R Ashwin both Rank 5 with 180 wickets)
    narine = bowl.loc[bowl["player"] == "SP Narine"].iloc[0]
    ashwin = bowl.loc[bowl["player"] == "R Ashwin"].iloc[0]
    assert int(narine["wickets"]) == 180
    assert int(ashwin["wickets"]) == 180
    assert int(narine["wickets_rank"]) == 5
    assert int(ashwin["wickets_rank"]) == 5
