"""Non-destructive data cleaning and standardization for IPL dataset (2008-2024)."""

from pathlib import Path
import pandas as pd

SEASON_MAP = {
    "2007/08": 2008,
    "2009": 2009,
    "2009/10": 2010,
    "2011": 2011,
    "2012": 2012,
    "2013": 2013,
    "2014": 2014,
    "2015": 2015,
    "2016": 2016,
    "2017": 2017,
    "2018": 2018,
    "2019": 2019,
    "2020/21": 2020,
    "2021": 2021,
    "2022": 2022,
    "2023": 2023,
    "2024": 2024,
}

TEAM_MAP = {
    "Delhi Daredevils": "Delhi Capitals",
    "Kings XI Punjab": "Punjab Kings",
    "Royal Challengers Bangalore": "Royal Challengers Bengaluru",
    "Rising Pune Supergiants": "Rising Pune Supergiant",
}

VENUE_MAP = {
    "Arun Jaitley Stadium, Delhi": "Arun Jaitley Stadium",
    "Feroz Shah Kotla": "Arun Jaitley Stadium",
    "Brabourne Stadium, Mumbai": "Brabourne Stadium",
    "Dr DY Patil Sports Academy, Mumbai": "Dr DY Patil Sports Academy",
    "Dr. Y.S. Rajasekhara Reddy ACA-VDCA Cricket Stadium, Visakhapatnam": (
        "Dr. Y.S. Rajasekhara Reddy ACA-VDCA Cricket Stadium"
    ),
    "Eden Gardens, Kolkata": "Eden Gardens",
    "Himachal Pradesh Cricket Association Stadium, Dharamsala": (
        "Himachal Pradesh Cricket Association Stadium"
    ),
    "M Chinnaswamy Stadium, Bengaluru": "M Chinnaswamy Stadium",
    "M.Chinnaswamy Stadium": "M Chinnaswamy Stadium",
    "MA Chidambaram Stadium, Chepauk": "MA Chidambaram Stadium",
    "MA Chidambaram Stadium, Chepauk, Chennai": "MA Chidambaram Stadium",
    "Maharashtra Cricket Association Stadium, Pune": "Maharashtra Cricket Association Stadium",
    "Subrata Roy Sahara Stadium": "Maharashtra Cricket Association Stadium",
    "Narendra Modi Stadium, Ahmedabad": "Narendra Modi Stadium",
    "Sardar Patel Stadium, Motera": "Narendra Modi Stadium",
    "Punjab Cricket Association IS Bindra Stadium, Mohali": (
        "Punjab Cricket Association IS Bindra Stadium"
    ),
    "Punjab Cricket Association IS Bindra Stadium, Mohali, Chandigarh": (
        "Punjab Cricket Association IS Bindra Stadium"
    ),
    "Punjab Cricket Association Stadium, Mohali": (
        "Punjab Cricket Association IS Bindra Stadium"
    ),
    "Rajiv Gandhi International Stadium, Uppal": "Rajiv Gandhi International Stadium",
    "Rajiv Gandhi International Stadium, Uppal, Hyderabad": "Rajiv Gandhi International Stadium",
    "Sawai Mansingh Stadium, Jaipur": "Sawai Mansingh Stadium",
    "Wankhede Stadium, Mumbai": "Wankhede Stadium",
}

CITY_BY_VENUE = {
    "Dubai International Cricket Stadium": "Dubai",
    "Sharjah Cricket Stadium": "Sharjah",
}

PLAYER_MAP = {
    "NA Saini": "Navdeep Saini",
}

BOWLER_WICKET_KINDS = {
    "caught",
    "bowled",
    "lbw",
    "stumped",
    "caught and bowled",
    "hit wicket",
}


def clean_matches(raw_matches: pd.DataFrame) -> pd.DataFrame:
    """Clean and standardize match-level records without dropping any rows."""
    df = raw_matches.copy()
    df["season_raw"] = df["season"].astype(str)
    df["season_year"] = df["season_raw"].map(SEASON_MAP).astype(int)
    df["date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")

    df["venue_raw"] = df["venue"]
    df["venue"] = df["venue"].replace(VENUE_MAP)

    for col in ("team1", "team2", "toss_winner"):
        df[col] = df[col].replace(TEAM_MAP)

    df["city"] = df["city"].fillna(df["venue"].map(CITY_BY_VENUE))
    df["winner"] = df["winner"].replace(TEAM_MAP).fillna("No Result")
    df["player_of_match"] = df["player_of_match"].fillna("Not Awarded")
    df["method"] = df["method"].fillna("Normal")
    df["super_over"] = df["super_over"].astype(str).str.upper()

    # Retain result_margin, target_runs, target_overs as NaN where genuinely absent
    return df


def clean_deliveries(raw_deliveries: pd.DataFrame) -> pd.DataFrame:
    """Clean deliveries, standardize players/teams, and add cricket rule flags."""
    df = raw_deliveries.copy()
    df.insert(0, "delivery_id", range(1, len(df) + 1))

    df["batting_team"] = df["batting_team"].replace(TEAM_MAP)
    df["bowling_team"] = df["bowling_team"].replace(TEAM_MAP)

    for col in ("batter", "bowler", "non_striker", "player_dismissed", "fielder"):
        df[col] = df[col].replace(PLAYER_MAP)

    df["extras_type"] = df["extras_type"].fillna("none")
    df["is_super_over"] = (df["inning"] > 2).astype(int)
    df["is_legal_ball"] = (~df["extras_type"].isin(["wides", "noballs"])).astype(int)
    df["is_ball_faced"] = (df["extras_type"] != "wides").astype(int)

    # Bowler runs conceded: exclude byes, legbyes, penalty, and extra byes off noballs
    df["bowler_runs_conceded"] = df["total_runs"]
    df.loc[df["extras_type"].isin(["byes", "legbyes", "penalty"]), "bowler_runs_conceded"] = 0
    df.loc[df["extras_type"] == "noballs", "bowler_runs_conceded"] = df["batsman_runs"] + 1

    df["is_bowler_wicket"] = (
        (df["is_wicket"] == 1) & (df["dismissal_kind"].isin(BOWLER_WICKET_KINDS))
    ).astype(int)

    return df


def run_cleaning(raw_dir: Path, processed_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load raw CSVs, apply cleaning, write cleaned CSVs, and return DataFrames."""
    processed_dir.mkdir(parents=True, exist_ok=True)
    raw_matches = pd.read_csv(raw_dir / "matches.csv")
    raw_deliveries = pd.read_csv(raw_dir / "deliveries.csv")

    cleaned_matches = clean_matches(raw_matches)
    cleaned_deliveries = clean_deliveries(raw_deliveries)

    cleaned_matches.to_csv(processed_dir / "cleaned_matches.csv", index=False)
    cleaned_deliveries.to_csv(processed_dir / "cleaned_deliveries.csv", index=False)
    return cleaned_matches, cleaned_deliveries
