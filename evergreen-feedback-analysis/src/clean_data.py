"""
clean_data.py
-------------
Turns the messy raw survey CSV into a clean, analysis-ready dataset using Pandas.

Cleaning steps (each one is logged so the report can summarise them):
  1. Remove exact duplicate submissions
  2. Trim spaces and fix upper/lower case in text columns
  3. Map alternative service names ("Police", "Roads"...) to official names
  4. Convert ratings to numbers and remove impossible values (not 1-5)
  5. Handle missing values (drop, fill, or label)
  6. Create helpful new columns (satisfaction level, complaint flag...)

Run on its own:  python -m src.clean_data
"""

import numpy as np
import pandas as pd

from . import config

RATING_COLUMNS = ["Satisfaction Rating", "Service Importance", "Urgency Rating"]
NO_COMPLAINT = "No Complaint"


def _canonical_lookup(valid_names):
    """Build {lowercase name: official name} so we can fix spelling/case."""
    return {name.lower(): name for name in valid_names}


def clean_dataset(raw_df=None, save=True):
    """Clean the raw survey data. Returns (clean_df, cleaning_log)."""
    if raw_df is None:
        raw_df = pd.read_csv(config.RAW_DATA_PATH)

    df = raw_df.copy()
    log = {"Raw rows": len(df)}

    # ---- 0. Tidy up column names ------------------------------------------
    df.columns = df.columns.str.strip()

    # ---- 1. Duplicates ----------------------------------------------------
    before = len(df)
    df = df.drop_duplicates().reset_index(drop=True)
    log["Exact duplicate rows removed"] = before - len(df)

    # Same citizen ID appearing twice with different content: keep the first
    before = len(df)
    df = df.drop_duplicates(subset="Citizen ID", keep="first").reset_index(drop=True)
    log["Repeated Citizen IDs removed"] = before - len(df)

    # ---- 2. Text columns: trim spaces and standardise case ----------------
    for col in ["Neighborhood", "Public Service", "Complaint Category", "Citizen Feedback"]:
        df[col] = df[col].astype("string").str.strip()
        df[col] = df[col].str.replace(r"\s+", " ", regex=True)

    # Neighborhoods -> official names (anything unrecognised becomes "Unknown")
    hood_lookup = _canonical_lookup(config.NEIGHBORHOODS)
    df["Neighborhood"] = df["Neighborhood"].str.lower().map(hood_lookup)
    log["Missing neighborhood (labelled 'Unknown')"] = int(df["Neighborhood"].isna().sum())
    df["Neighborhood"] = df["Neighborhood"].fillna("Unknown").astype(str)

    # Services -> official names, also using the alias dictionary
    service_lookup = _canonical_lookup(config.SERVICES)
    service_lookup.update(config.SERVICE_ALIASES)
    lowered = df["Public Service"].str.lower()
    fixed_services = lowered.map(service_lookup)
    log["Service names standardised"] = int(
        (fixed_services.notna() & (df["Public Service"] != fixed_services)).sum()
    )
    df["Public Service"] = fixed_services

    # Complaint categories -> official names
    all_categories = [NO_COMPLAINT] + [
        c for svc in config.SERVICES.values() for c in svc["complaints"]
    ]
    cat_lookup = _canonical_lookup(all_categories)
    df["Complaint Category"] = df["Complaint Category"].str.lower().map(cat_lookup)
    log["Missing complaint category (labelled 'Uncategorized')"] = int(df["Complaint Category"].isna().sum())
    df["Complaint Category"] = df["Complaint Category"].fillna("Uncategorized").astype(str)

    # Rows with no usable service cannot be analysed
    before = len(df)
    df = df.dropna(subset=["Public Service"]).reset_index(drop=True)
    log["Rows dropped: unknown service"] = before - len(df)
    df["Public Service"] = df["Public Service"].astype(str)

    # ---- 3. Ratings: numbers only, and only between 1 and 5 ---------------
    non_numeric = out_of_range = 0
    for col in RATING_COLUMNS:
        original_present = df[col].notna().sum()
        numeric = pd.to_numeric(df[col], errors="coerce")
        non_numeric += int(original_present - numeric.notna().sum())

        invalid = numeric.notna() & ~numeric.between(1, 5)
        out_of_range += int(invalid.sum())
        numeric[invalid] = np.nan
        df[col] = numeric
    log["Non-numeric ratings set to missing"] = non_numeric
    log["Out-of-range ratings (not 1-5) set to missing"] = out_of_range

    # ---- 4. Missing values ------------------------------------------------
    # Satisfaction is our key measure, so rows without it are dropped.
    before = len(df)
    df = df.dropna(subset=["Satisfaction Rating"]).reset_index(drop=True)
    log["Rows dropped: missing satisfaction"] = before - len(df)

    # Importance / urgency: fill with the median for that service.
    for col in ["Service Importance", "Urgency Rating"]:
        log[f"Missing '{col}' filled with service median"] = int(df[col].isna().sum())
        medians = df.groupby("Public Service")[col].transform("median")
        df[col] = df[col].fillna(medians).round()

    df["Citizen Feedback"] = df["Citizen Feedback"].fillna("No feedback provided").astype(str)
    log["Missing feedback text (labelled)"] = int((df["Citizen Feedback"] == "No feedback provided").sum())

    for col in RATING_COLUMNS:
        df[col] = df[col].astype(int)

    # ---- 5. Dates -----------------------------------------------------------
    df["Survey Date"] = pd.to_datetime(df["Survey Date"], errors="coerce")

    # ---- 6. New helper columns ---------------------------------------------
    df["Satisfaction Level"] = pd.cut(
        df["Satisfaction Rating"], bins=[0, config.DISSATISFIED_MAX, 3, 5],
        labels=["Dissatisfied", "Neutral", "Satisfied"],
    ).astype(str)
    df["Is Dissatisfied"] = df["Satisfaction Rating"] <= config.DISSATISFIED_MAX
    df["Has Complaint"] = ~df["Complaint Category"].isin([NO_COMPLAINT, "Uncategorized"])

    log["Clean rows"] = len(df)
    log["Rows removed in total"] = log["Raw rows"] - log["Clean rows"]

    if save:
        config.CLEAN_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(config.CLEAN_DATA_PATH, index=False)
        print(f"[clean] {log['Raw rows']:,} raw rows -> {log['Clean rows']:,} clean rows "
              f"-> {config.CLEAN_DATA_PATH}")
    return df, log


if __name__ == "__main__":
    _, cleaning_log = clean_dataset()
    for key, value in cleaning_log.items():
        print(f"  {key}: {value}")
