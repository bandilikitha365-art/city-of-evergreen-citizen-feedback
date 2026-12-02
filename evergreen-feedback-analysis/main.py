"""
main.py - run the whole City of Evergreen Citizen Feedback Analysis pipeline.

Usage:
    python main.py                 # use the existing raw CSV (creates it if missing)
    python main.py --regenerate    # create a fresh synthetic raw dataset first

Pipeline:  generate data -> clean -> analyse -> charts -> final report
"""

import argparse

from src import analysis, clean_data, config, generate_data, report, visualize


def main():
    parser = argparse.ArgumentParser(description="City of Evergreen - Citizen Feedback Analysis")
    parser.add_argument("--regenerate", action="store_true",
                        help="regenerate the synthetic raw dataset before analysing")
    args = parser.parse_args()

    print("=" * 62)
    print(" City of Evergreen - Citizen Feedback Analysis")
    print("=" * 62)

    # Step 1: raw data
    if args.regenerate or not config.RAW_DATA_PATH.exists():
        generate_data.generate_dataset()
    else:
        print(f"[generate] Using existing raw data: {config.RAW_DATA_PATH.name}")

    # Step 2: cleaning
    clean_df, cleaning_log = clean_data.clean_dataset()

    # Step 3: analysis
    results = analysis.run_all_analysis(clean_df)

    # Step 4: charts
    visualize.create_all_charts(results)

    # Step 5: report
    report.build_report(results, cleaning_log)

    # Quick console summary
    print("\n--- Quick summary " + "-" * 44)
    print(f"Average satisfaction : {results['overall']['avg_satisfaction']:.2f} / 5")
    print("Top 3 complaints     :",
          "; ".join(results["complaints"]["Complaint Category"].head(3)))
    critical = results["priority"].query("`Priority Tier` == 'Critical'")["Public Service"].tolist()
    print("Needs immediate care :", ", ".join(critical) if critical else "none")
    print("\nDone! Open reports/final_insights_report.md and outputs/charts/")


if __name__ == "__main__":
    main()
