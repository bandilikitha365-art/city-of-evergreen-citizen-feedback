"""
report.py
---------
Writes the final insights report (Markdown) from the analysis results.
All numbers in the report are calculated from the data, so if the dataset
changes, the report updates automatically.
"""

import pandas as pd

from . import config


def md_table(df, decimals=2):
    """Turn a DataFrame into a Markdown table (no extra libraries needed)."""
    def fmt(value):
        if isinstance(value, float):
            return f"{value:.{decimals}f}"
        return str(value)

    header = "| " + " | ".join(df.columns) + " |"
    divider = "| " + " | ".join("---" for _ in df.columns) + " |"
    rows = ["| " + " | ".join(fmt(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join([header, divider] + rows)


def _bullets(items):
    return "\n".join(f"- {item}" for item in items)


def build_report(results, cleaning_log):
    o = results["overall"]
    complaints = results["complaints"]
    by_service = results["complaints_by_service"].set_index("Public Service")
    summary = results["service_summary"]
    valued = results["most_valued"]
    lowest = results["lowest_satisfaction"]
    highest = results["highest_satisfaction"]
    priority = results["priority"]
    hoods = results["neighborhoods"]
    hot = results["hotspots"]

    critical = priority[priority["Priority Tier"] == "Critical"]
    high = priority[priority["Priority Tier"] == "High"]
    urgent = pd.concat([critical, high])
    top3 = complaints.head(3)
    worst_hoods = hoods.head(2)
    best_hood = hoods.iloc[-1]

    def names(frame):
        items = list(frame["Public Service"])
        if not items:
            return "none"
        if len(items) == 1:
            return items[0]
        return ", ".join(items[:-1]) + " and " + items[-1]

    # ------------------------------------------------------------------ summary
    exec_points = [
        f"**{o['responses']:,} valid survey responses** were analysed "
        f"({o['survey_start']:%d %b %Y} to {o['survey_end']:%d %b %Y}). "
        f"Average satisfaction across all services is **{o['avg_satisfaction']:.2f} / 5**, and "
        f"**{o['pct_dissatisfied']:.0f}%** of ratings are dissatisfied (1-2).",
        f"The **most common complaints** are *{top3.iloc[0]['Complaint Category']}* "
        f"({top3.iloc[0]['Public Service']}), *{top3.iloc[1]['Complaint Category']}* "
        f"({top3.iloc[1]['Public Service']}) and *{top3.iloc[2]['Complaint Category']}* "
        f"({top3.iloc[2]['Public Service']}).",
        f"Citizens **value most**: {', '.join(valued['Public Service'].head(3))} "
        f"(average importance {valued['Avg Importance'].head(3).min():.2f}-{valued['Avg Importance'].head(3).max():.2f} / 5).",
        f"**Lowest satisfaction**: {lowest.iloc[0]['Public Service']} "
        f"({lowest.iloc[0]['Avg Satisfaction']:.2f}), {lowest.iloc[1]['Public Service']} "
        f"({lowest.iloc[1]['Avg Satisfaction']:.2f}) and {lowest.iloc[2]['Public Service']} "
        f"({lowest.iloc[2]['Avg Satisfaction']:.2f}).",
        f"**Immediate attention (Critical tier):** {names(critical)}. "
        f"High-priority: {names(high)}.",
        f"**Neighborhood gap:** {worst_hoods.iloc[0]['Neighborhood']} "
        f"({worst_hoods.iloc[0]['Avg Satisfaction']:.2f}) and {worst_hoods.iloc[1]['Neighborhood']} "
        f"({worst_hoods.iloc[1]['Avg Satisfaction']:.2f}) are least satisfied, while "
        f"{best_hood['Neighborhood']} is happiest ({best_hood['Avg Satisfaction']:.2f}).",
    ]

    # --------------------------------------------------------------- cleaning
    clean_rows = [(k, v) for k, v in cleaning_log.items()]
    cleaning_table = pd.DataFrame(clean_rows, columns=["Cleaning step", "Rows / values affected"])

    # --------------------------------------------------------------- findings
    complaints_view = complaints.head(10)[
        ["Complaint Category", "Public Service", "Complaints", "Share of Complaints (%)", "Avg Satisfaction"]]
    service_totals = results["complaints_by_service"][
        ["Public Service", "Total Complaints", "Top Complaint"]].head(5)
    valued_view = valued.copy()
    lowest_view = lowest.copy()
    priority_view = priority[["Public Service", "Avg Importance", "Avg Urgency", "Avg Satisfaction",
                              "Priority Score", "Priority Tier"]]
    hood_view = hoods[["Neighborhood", "Responses", "Avg Satisfaction", "Dissatisfied (%)",
                       "Complaint Rate (%)"]]
    hot_view = hot.head(8)[["Neighborhood", "Public Service", "Responses", "Avg Satisfaction", "Avg Urgency"]]

    # --------------------------------------------------------- recommendations
    rec_blocks = []
    for _, row in urgent.iterrows():
        service = row["Public Service"]
        top_c = by_service.loc[service]
        # worst neighborhood for this service
        matrix_col = results["neighborhood_matrix"][service].sort_values()
        worst_place = matrix_col.index[0]
        actions = _bullets(config.SERVICE_RECOMMENDATIONS[service])
        rec_blocks.append(
            f"#### {service}  ({row['Priority Tier']} - score {row['Priority Score']:.2f})\n\n"
            f"*Evidence:* average satisfaction {row['Avg Satisfaction']:.2f}, "
            f"{row['Dissatisfied (%)']:.0f}% dissatisfied, importance {row['Avg Importance']:.2f}, "
            f"urgency {row['Avg Urgency']:.2f}. Top complaint: **{top_c['Top Complaint']}** "
            f"({int(top_c['Top Complaint Count'])} complaints). Least satisfied area: **{worst_place}** "
            f"({matrix_col.iloc[0]:.2f}).\n\n"
            f"*Recommended actions:*\n{actions}\n"
        )

    medium = priority[priority["Priority Tier"] == "Medium"]
    low = priority[priority["Priority Tier"] == "Low"]

    hood_recs = []
    for _, row in worst_hoods.iterrows():
        h = row["Neighborhood"]
        worst_service = results["neighborhood_matrix"].loc[h].sort_values()
        hood_recs.append(
            f"**{h}** (avg {row['Avg Satisfaction']:.2f}; {row['Dissatisfied (%)']:.0f}% dissatisfied): "
            f"lowest-rated services are {worst_service.index[0]} ({worst_service.iloc[0]:.2f}) and "
            f"{worst_service.index[1]} ({worst_service.iloc[1]:.2f}). "
            f"Create a neighborhood action plan and hold a community meeting within 60 days."
        )

    strengths = ", ".join(f"{r['Public Service']} ({r['Avg Satisfaction']:.2f})" for _, r in highest.iterrows())

    report = f"""# City of Evergreen - Citizen Feedback Analysis
## Final Insights Report

*Prepared for the City of Evergreen service departments. Based on synthetic sample data
created for demonstration; replace `data/raw/citizen_feedback_raw.csv` with real survey
results and re-run `python main.py` to update this report.*

---

## 1. Executive Summary

{_bullets(exec_points)}

**Bottom line:** resources should go first to {names(critical)}, where citizens say the
service matters a lot, want action quickly and are unhappy with the current service.
Strengths such as {strengths} should be protected.

---

## 2. Data and Method

- **Survey size:** {cleaning_log['Raw rows']:,} raw rows; **{cleaning_log['Clean rows']:,} rows** after cleaning.
- **Fields:** Citizen ID, Neighborhood, Public Service, Complaint Category,
  Satisfaction (1-5), Service Importance (1-5), Urgency (1-5), Citizen Feedback, Survey Date.
- **Tools:** Python, Pandas (cleaning and analysis), Matplotlib and Seaborn (charts).
- **Satisfaction levels:** 1-2 = dissatisfied, 3 = neutral, 4-5 = satisfied.
- **Priority score** (1-5 scale) = 0.30 x Importance + 0.30 x Urgency + 0.40 x (6 - Satisfaction).
  Tiers: Critical >= {config.PRIORITY_TIERS[0][0]:.2f}, High >= {config.PRIORITY_TIERS[1][0]:.2f},
  Medium >= {config.PRIORITY_TIERS[2][0]:.2f}, otherwise Low.

### Data cleaning summary

{md_table(cleaning_table, 0)}

---

## 3. Findings

### 3.1 Most common complaints

{md_table(complaints_view)}

![Complaint frequency](../outputs/charts/complaint_frequency.png)

Services generating the most complaints overall:

{md_table(service_totals)}

### 3.2 Most valued services

Citizens were asked how important each service is. The services below are valued most.
Notice how some highly valued services are also rated poorly - these are the biggest gaps.

{md_table(valued_view)}

![Service importance](../outputs/charts/service_importance.png)

### 3.3 Lowest-satisfaction services

{md_table(lowest_view)}

![Service satisfaction](../outputs/charts/service_satisfaction.png)

### 3.4 Services requiring immediate attention

{md_table(priority_view)}

![Service priority](../outputs/charts/service_priority.png)

![Priority matrix](../outputs/charts/priority_matrix.png)

### 3.5 Neighborhood comparison

{md_table(hood_view)}

Lowest-rated neighborhood + service combinations (at least {config.MIN_HOTSPOT_RESPONSES} responses):

{md_table(hot_view)}

![Neighborhood comparison](../outputs/charts/neighborhood_comparison.png)

---

## 4. Recommendations

### 4.1 Immediate action (next 0-3 months)

{chr(10).join(rec_blocks)}

### 4.2 Neighborhood-focused actions

{_bullets(hood_recs)}
- Use the hotspot table above to schedule **targeted crews** (for example, drain-clearing or
  pothole repair) in the exact neighborhoods where ratings are lowest.

### 4.3 Medium-term improvements (3-12 months)

Services in the Medium tier ({names(medium)}) are not emergencies but still have clear
complaints. Examples of actions:

{_bullets([f"**{r['Public Service']}**: {config.SERVICE_RECOMMENDATIONS[r['Public Service']][0]}" for _, r in medium.iterrows()])}

### 4.4 Protect what works

{names(low)} score well and are lower priority. Keep funding stable, and use their practices
as a model for other departments.

### 4.5 Improve how the city listens

- Publish a **"You said, we did"** update every quarter so citizens see the survey leads to action.
- Run this survey twice a year and track the KPIs below.
- Add GPS/location or ward numbers to survey responses to sharpen neighborhood analysis.

---

## 5. Suggested KPIs

| Area | KPI | Suggested target |
| --- | --- | --- |
| Overall | Average satisfaction | +0.3 points within 12 months |
| Critical services | Share of dissatisfied citizens | Reduce by 10 percentage points |
| Roads / Lighting / Drainage | Average days to fix a reported issue | 7 days or less |
| Neighborhood equity | Gap between best and worst neighborhood | Under 0.5 points |
| Citizen engagement | Survey responses | Increase by 25% |

---

## 6. Limitations

- The dataset is **synthetic**; real-world patterns and numbers will differ.
- Survey respondents may not represent all residents (self-selection bias).
- Priority scores depend on the chosen weights (`PRIORITY_WEIGHTS` in `src/config.py`); try other weights to test how stable the ranking is.
- Neighborhood + service pairs have small samples; treat hotspot averages as indicators, not proof.
- Free-text feedback was used for context only; a future version could add text/sentiment analysis.

---

*Generated automatically by `python main.py`. Charts are in `outputs/charts/`, tables in `outputs/tables/`.*
"""
    config.REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    config.REPORT_PATH.write_text(report, encoding="utf-8")
    print(f"[report] Saved report -> {config.REPORT_PATH}")
    return report
