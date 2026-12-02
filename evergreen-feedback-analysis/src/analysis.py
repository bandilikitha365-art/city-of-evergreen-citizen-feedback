"""
analysis.py
-----------
All the number-crunching lives here. Every function takes the *clean* DataFrame
and returns a small summary table (also a DataFrame) that answers one question.

Questions answered:
  1. What are the most common complaints?          -> complaint_frequency()
  2. Which services do citizens value most?         -> service_summary()
  3. Which services have the lowest satisfaction?   -> service_summary()
  4. Which services need immediate attention?       -> priority_table()
  5. How do neighborhoods compare?                  -> neighborhood_summary(), hotspots()
"""

import pandas as pd

from . import config

NOT_A_COMPLAINT = ["No Complaint", "Uncategorized"]


# ----------------------------------------------------------------------------
# 1. Complaints
# ----------------------------------------------------------------------------
def complaint_frequency(df):
    """Count how often each complaint category appears (excluding 'No Complaint')."""
    complaints = df[df["Has Complaint"]]
    table = (
        complaints.groupby(["Complaint Category", "Public Service"])
        .agg(**{
            "Complaints": ("Citizen ID", "count"),
            "Avg Satisfaction": ("Satisfaction Rating", "mean"),
            "Avg Urgency": ("Urgency Rating", "mean"),
        })
        .reset_index()
        .sort_values("Complaints", ascending=False)
        .reset_index(drop=True)
    )
    table["Share of Complaints (%)"] = table["Complaints"] / table["Complaints"].sum() * 100
    return table


def complaints_by_service(df):
    """Total complaints per service plus its single most common complaint."""
    freq = complaint_frequency(df)
    totals = freq.groupby("Public Service")["Complaints"].sum().rename("Total Complaints")
    top = freq.loc[freq.groupby("Public Service")["Complaints"].idxmax(),
                   ["Public Service", "Complaint Category", "Complaints"]]
    top = top.rename(columns={"Complaint Category": "Top Complaint",
                              "Complaints": "Top Complaint Count"}).set_index("Public Service")
    return totals.to_frame().join(top).sort_values("Total Complaints", ascending=False).reset_index()


# ----------------------------------------------------------------------------
# 2 & 3. Service-level summary (importance + satisfaction)
# ----------------------------------------------------------------------------
def service_summary(df):
    """One row per service with averages and percentages."""
    summary = (
        df.groupby("Public Service")
        .agg(**{
            "Responses": ("Citizen ID", "count"),
            "Avg Satisfaction": ("Satisfaction Rating", "mean"),
            "Avg Importance": ("Service Importance", "mean"),
            "Avg Urgency": ("Urgency Rating", "mean"),
            "Dissatisfied (%)": ("Is Dissatisfied", "mean"),
            "Complaint Rate (%)": ("Has Complaint", "mean"),
        })
        .reset_index()
    )
    summary["Dissatisfied (%)"] *= 100
    summary["Complaint Rate (%)"] *= 100

    # "Important" = rated 4 or 5 on the importance scale
    important = (
        df.assign(_imp=df["Service Importance"] >= 4)
        .groupby("Public Service")["_imp"].mean().mul(100)
        .rename("Rated Important (%)")
    )
    return summary.merge(important, on="Public Service")


def most_valued_services(summary, top_n=5):
    """Services citizens care about most (highest average importance)."""
    return (summary.sort_values(["Avg Importance", "Rated Important (%)"], ascending=False)
            [["Public Service", "Avg Importance", "Rated Important (%)", "Avg Satisfaction"]]
            .head(top_n).reset_index(drop=True))


def lowest_satisfaction_services(summary, top_n=5):
    """Services with the lowest average satisfaction."""
    return (summary.sort_values("Avg Satisfaction")
            [["Public Service", "Avg Satisfaction", "Dissatisfied (%)", "Avg Importance"]]
            .head(top_n).reset_index(drop=True))


def highest_satisfaction_services(summary, top_n=3):
    """Services with the highest average satisfaction."""
    return (summary.sort_values("Avg Satisfaction", ascending=False)
            [["Public Service", "Avg Satisfaction", "Dissatisfied (%)", "Avg Importance"]]
            .head(top_n).reset_index(drop=True))


# ----------------------------------------------------------------------------
# 4. Priority score
# ----------------------------------------------------------------------------
def _tier_for(score):
    for minimum, name in config.PRIORITY_TIERS:
        if score >= minimum:
            return name
    return "Low"


def priority_table(summary):
    """
    Priority Score = 0.30 x Importance + 0.30 x Urgency + 0.40 x (6 - Satisfaction)

    A service scores high when citizens think it is important, want it fixed
    urgently, and are unhappy with it. Weights live in config.PRIORITY_WEIGHTS.
    """
    w = config.PRIORITY_WEIGHTS
    table = summary.copy()
    table["Priority Score"] = (
        w["importance"] * table["Avg Importance"]
        + w["urgency"] * table["Avg Urgency"]
        + w["dissatisfaction"] * (6 - table["Avg Satisfaction"])
    )
    table["Priority Tier"] = table["Priority Score"].apply(_tier_for)
    return table.sort_values("Priority Score", ascending=False).reset_index(drop=True)


# ----------------------------------------------------------------------------
# 5. Neighborhoods
# ----------------------------------------------------------------------------
def neighborhood_summary(df):
    """Compare neighborhoods on satisfaction, urgency and complaints."""
    known = df[df["Neighborhood"] != "Unknown"]
    table = (
        known.groupby("Neighborhood")
        .agg(**{
            "Responses": ("Citizen ID", "count"),
            "Avg Satisfaction": ("Satisfaction Rating", "mean"),
            "Avg Urgency": ("Urgency Rating", "mean"),
            "Dissatisfied (%)": ("Is Dissatisfied", "mean"),
            "Complaint Rate (%)": ("Has Complaint", "mean"),
        })
        .reset_index()
    )
    table["Dissatisfied (%)"] *= 100
    table["Complaint Rate (%)"] *= 100
    return table.sort_values("Avg Satisfaction").reset_index(drop=True)


def neighborhood_service_matrix(df):
    """Average satisfaction for every neighborhood x service pair (for the heatmap)."""
    known = df[df["Neighborhood"] != "Unknown"]
    return known.pivot_table(index="Neighborhood", columns="Public Service",
                             values="Satisfaction Rating", aggfunc="mean")


def hotspots(df, top_n=10):
    """
    Neighborhood + service pairs with the lowest satisfaction. These are the
    most local, most actionable problem areas. Pairs with very few responses
    are ignored because their averages would be unreliable.
    """
    known = df[df["Neighborhood"] != "Unknown"]
    table = (
        known.groupby(["Neighborhood", "Public Service"])
        .agg(**{
            "Responses": ("Citizen ID", "count"),
            "Avg Satisfaction": ("Satisfaction Rating", "mean"),
            "Avg Urgency": ("Urgency Rating", "mean"),
        })
        .reset_index()
    )
    table = table[table["Responses"] >= config.MIN_HOTSPOT_RESPONSES]
    return table.sort_values("Avg Satisfaction").head(top_n).reset_index(drop=True)


# ----------------------------------------------------------------------------
# Run everything
# ----------------------------------------------------------------------------
def run_all_analysis(df, save=True):
    """Run every analysis, save each table as CSV, and return them in a dict."""
    summary = service_summary(df)
    results = {
        "overall": {
            "responses": len(df),
            "avg_satisfaction": df["Satisfaction Rating"].mean(),
            "avg_importance": df["Service Importance"].mean(),
            "avg_urgency": df["Urgency Rating"].mean(),
            "pct_dissatisfied": df["Is Dissatisfied"].mean() * 100,
            "pct_with_complaint": df["Has Complaint"].mean() * 100,
            "survey_start": df["Survey Date"].min(),
            "survey_end": df["Survey Date"].max(),
        },
        "complaints": complaint_frequency(df),
        "complaints_by_service": complaints_by_service(df),
        "service_summary": summary.sort_values("Avg Satisfaction").reset_index(drop=True),
        "most_valued": most_valued_services(summary),
        "lowest_satisfaction": lowest_satisfaction_services(summary),
        "highest_satisfaction": highest_satisfaction_services(summary),
        "priority": priority_table(summary),
        "neighborhoods": neighborhood_summary(df),
        "neighborhood_matrix": neighborhood_service_matrix(df),
        "hotspots": hotspots(df),
    }

    if save:
        config.TABLES_DIR.mkdir(parents=True, exist_ok=True)
        for name in ["complaints", "complaints_by_service", "service_summary", "most_valued",
                     "lowest_satisfaction", "priority", "neighborhoods", "hotspots"]:
            results[name].round(2).to_csv(config.TABLES_DIR / f"{name}.csv", index=False)
        results["neighborhood_matrix"].round(2).to_csv(config.TABLES_DIR / "neighborhood_service_matrix.csv")
        print(f"[analysis] Saved summary tables -> {config.TABLES_DIR}")
    return results
