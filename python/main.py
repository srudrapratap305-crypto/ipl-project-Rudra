"""End-to-end ETL, aggregation, and validation entrypoint for the IPL Dashboard."""

from pathlib import Path
from clean_data import run_cleaning
from aggregate_stats import run_aggregations
from validation import run_validation


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    raw_dir = root / "data" / "raw"
    processed_dir = root / "data" / "processed"
    validation_dir = root / "data" / "validation"

    print("[1/3] Cleaning raw IPL matches & deliveries...")
    cleaned_matches, cleaned_deliveries = run_cleaning(raw_dir, processed_dir)
    print(
        f"      Matches: {len(cleaned_matches):,} | Deliveries: {len(cleaned_deliveries):,} "
        f"| Unique Venues: {cleaned_matches['venue'].nunique()} "
        f"| Unique Teams: {cleaned_matches['team1'].nunique()}"
    )

    print("[2/3] Computing batting, bowling, season, and player comparison tables...")
    aggs = run_aggregations(cleaned_matches, cleaned_deliveries, processed_dir)
    for name, df in aggs.items():
        print(f"      {name}: {len(df):,} rows")

    print("[3/3] Running automated validation & 5-player official verification...")
    val_df, five_df = run_validation(
        cleaned_matches, cleaned_deliveries, aggs, validation_dir
    )
    passed = int(val_df["passed"].sum())
    print(f"      Automated checks passed: {passed}/{len(val_df)}")
    for _, r in five_df.iterrows():
        print(
            f"      {r['player_display']:15s} | Runs: {r['calc_runs']} (ref {r['official_runs']}) "
            f"| Avg: {r['calc_avg']} | SR: {r['calc_sr']} | {r['status']}"
        )
    if passed != len(val_df):
        raise SystemExit("Validation checks failed!")


if __name__ == "__main__":
    main()
