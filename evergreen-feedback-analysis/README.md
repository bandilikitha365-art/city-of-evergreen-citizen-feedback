# City of Evergreen – Citizen Feedback Analysis

A beginner-friendly **Python data analysis project** that turns citizen survey feedback into
clear, actionable insights for city departments.

**Tech stack:** Python · Pandas · Matplotlib · Seaborn

> **Data note:** Real survey data is not available, so this project uses a **synthetic (simulated)
> dataset** that follows realistic patterns. You can replace it with real survey data
> (same columns) and re-run the project.

---

## What the project answers

| Question | Where you find the answer |
| --- | --- |
| What are the most common complaints? | `complaint_frequency.png`, report §3.1 |
| Which services do citizens value most? | `service_importance.png`, report §3.2 |
| Which services have the lowest satisfaction? | `service_satisfaction.png`, report §3.3 |
| Which services need immediate attention? | `service_priority.png`, `priority_matrix.png`, report §3.4 |
| How do neighborhoods compare? | `neighborhood_comparison.png`, report §3.5 |
| What should the city do next? | report §4 (recommendations) |

---

## Project structure

```
evergreen-feedback-analysis/
├── main.py                         # run this: executes the full pipeline
├── requirements.txt                # Python packages needed
├── README.md
├── data/
│   ├── raw/citizen_feedback_raw.csv          # messy synthetic survey (1,530 rows)
│   └── processed/citizen_feedback_clean.csv  # cleaned dataset (1,462 rows)
├── src/
│   ├── config.py                   # all settings: paths, services, weights
│   ├── generate_data.py            # creates the synthetic raw dataset
│   ├── clean_data.py               # Pandas data cleaning
│   ├── analysis.py                 # complaints, satisfaction, priority, neighborhoods
│   ├── visualize.py                # Matplotlib + Seaborn charts
│   └── report.py                   # writes the final insights report
├── outputs/
│   ├── charts/                     # 6 PNG charts
│   └── tables/                     # summary tables as CSV
└── reports/
    └── final_insights_report.md    # findings + recommendations
```

---

## How to run

**1. Install Python 3.9 or newer**, then (optional but recommended) create a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
```

**2. Install the packages**

```bash
pip install -r requirements.txt
```

**3. Run the project**

```bash
python main.py
```

This cleans the data, runs the analysis, draws all charts and writes the report.
To create a brand-new synthetic dataset first, use:

```bash
python main.py --regenerate
```

---

## Dataset columns

| Column | Description |
| --- | --- |
| Citizen ID | Unique respondent ID (e.g. `CIT-0042`) |
| Neighborhood | One of 8 Evergreen neighborhoods |
| Public Service | One of 11 city services (roads, water, police, parks…) |
| Complaint Category | Specific complaint, or `No Complaint` |
| Satisfaction Rating | 1 (very dissatisfied) – 5 (very satisfied) |
| Service Importance | 1 (not important) – 5 (extremely important) |
| Urgency Rating | 1 (can wait) – 5 (needs action now) |
| Citizen Feedback | Short free-text comment |
| Survey Date | Date the response was submitted |

The raw file deliberately contains **realistic problems** such as duplicates, extra spaces,
inconsistent capitalisation, alternative service names (“Police”, “Roads”), missing values and
impossible ratings (0, 6, 9, “N/A”), so the cleaning step has real work to do.

---

## Data cleaning (Pandas)

1. Remove exact duplicate submissions and repeated Citizen IDs
2. Trim spaces and fix capitalisation
3. Map alternative names to official service and neighborhood names
4. Convert ratings to numbers; treat anything outside 1–5 as missing
5. Drop rows with no satisfaction rating; fill missing importance/urgency with the service median
6. Label missing text (`Unknown`, `Uncategorized`, `No feedback provided`)
7. Add helper columns: `Satisfaction Level`, `Is Dissatisfied`, `Has Complaint`

A step-by-step count of what was fixed appears in the final report.

---

## How "priority" is calculated

```
Priority Score = 0.30 × Importance + 0.30 × Urgency + 0.40 × (6 − Satisfaction)
```

A service scores high when citizens think it matters, want it fixed urgently, **and** are unhappy
with it. Services are placed in tiers: **Critical** (≥ 3.8), **High** (≥ 3.4), **Medium** (≥ 2.8)
and **Low**. You can change the weights and thresholds in `src/config.py`.

---

## Sample results (with the included dataset)

- Average satisfaction: **3.21 / 5**; 28% of ratings are dissatisfied
- Top complaints: **Potholes & Road Damage**, **Broken or Dark Streetlights**, **Infrequent Bus Service**
- Most valued services: Fire & Emergency, Police, Water Supply
- Lowest satisfaction: **Road Maintenance (2.26)**, **Drainage & Sewage (2.37)**, Public Transportation (2.76)
- **Critical priority:** Drainage & Sewage and Road Maintenance
- Least satisfied neighborhoods: **Eastgate** and **Old Mill**

See `reports/final_insights_report.md` for full tables, charts and recommendations.

---

## Customisation ideas

- Replace `data/raw/citizen_feedback_raw.csv` with real survey data (keep the same column names)
- Change services, neighborhoods or the number of responses in `src/config.py`
- Try different priority weights to test how stable the ranking is

## Possible extensions

- Sentiment analysis or word clouds on the `Citizen Feedback` text
- Trend analysis over `Survey Date`
- A Streamlit dashboard for city staff
- Statistical tests (e.g. ANOVA) to confirm neighborhood differences

---

*Built as a portfolio / college project. All data is synthetic and for demonstration only.*
