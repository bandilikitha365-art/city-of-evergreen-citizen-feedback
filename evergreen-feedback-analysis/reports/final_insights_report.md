# City of Evergreen - Citizen Feedback Analysis
## Final Insights Report

*Prepared for the City of Evergreen service departments. Based on synthetic sample data
created for demonstration; replace `data/raw/citizen_feedback_raw.csv` with real survey
results and re-run `python main.py` to update this report.*

---

## 1. Executive Summary

- **1,462 valid survey responses** were analysed (01 Sep 2026 to 15 Nov 2026). Average satisfaction across all services is **3.21 / 5**, and **28%** of ratings are dissatisfied (1-2).
- The **most common complaints** are *Potholes & Road Damage* (Road Maintenance), *Broken or Dark Streetlights* (Street Lighting) and *Infrequent Bus Service* (Public Transportation).
- Citizens **value most**: Fire & Emergency Services, Public Safety (Police), Water Supply (average importance 4.57-4.59 / 5).
- **Lowest satisfaction**: Road Maintenance (2.26), Drainage & Sewage (2.37) and Public Transportation (2.76).
- **Immediate attention (Critical tier):** Drainage & Sewage and Road Maintenance. High-priority: Public Safety (Police), Public Health Clinics, Street Lighting and Water Supply.
- **Neighborhood gap:** Eastgate (2.62) and Old Mill (2.79) are least satisfied, while Maple Heights is happiest (3.59).

**Bottom line:** resources should go first to Drainage & Sewage and Road Maintenance, where citizens say the
service matters a lot, want action quickly and are unhappy with the current service.
Strengths such as Fire & Emergency Services (4.30), Public Libraries (4.13), Parks & Recreation (3.91) should be protected.

---

## 2. Data and Method

- **Survey size:** 1,530 raw rows; **1,462 rows** after cleaning.
- **Fields:** Citizen ID, Neighborhood, Public Service, Complaint Category,
  Satisfaction (1-5), Service Importance (1-5), Urgency (1-5), Citizen Feedback, Survey Date.
- **Tools:** Python, Pandas (cleaning and analysis), Matplotlib and Seaborn (charts).
- **Satisfaction levels:** 1-2 = dissatisfied, 3 = neutral, 4-5 = satisfied.
- **Priority score** (1-5 scale) = 0.30 x Importance + 0.30 x Urgency + 0.40 x (6 - Satisfaction).
  Tiers: Critical >= 3.80, High >= 3.40,
  Medium >= 2.80, otherwise Low.

### Data cleaning summary

| Cleaning step | Rows / values affected |
| --- | --- |
| Raw rows | 1530 |
| Exact duplicate rows removed | 30 |
| Repeated Citizen IDs removed | 0 |
| Missing neighborhood (labelled 'Unknown') | 8 |
| Service names standardised | 134 |
| Missing complaint category (labelled 'Uncategorized') | 15 |
| Rows dropped: unknown service | 0 |
| Non-numeric ratings set to missing | 0 |
| Out-of-range ratings (not 1-5) set to missing | 14 |
| Rows dropped: missing satisfaction | 38 |
| Missing 'Service Importance' filled with service median | 26 |
| Missing 'Urgency Rating' filled with service median | 20 |
| Missing feedback text (labelled) | 50 |
| Clean rows | 1462 |
| Rows removed in total | 68 |

---

## 3. Findings

### 3.1 Most common complaints

| Complaint Category | Public Service | Complaints | Share of Complaints (%) | Avg Satisfaction |
| --- | --- | --- | --- | --- |
| Potholes & Road Damage | Road Maintenance | 71 | 7.67 | 2.07 |
| Broken or Dark Streetlights | Street Lighting | 53 | 5.72 | 2.58 |
| Infrequent Bus Service | Public Transportation | 45 | 4.86 | 2.60 |
| Slow Response Time | Public Safety (Police) | 44 | 4.75 | 2.73 |
| Flooding During Rain | Drainage & Sewage | 42 | 4.54 | 2.14 |
| Frequent Delays | Public Transportation | 39 | 4.21 | 2.54 |
| Sewage Odor & Leaks | Drainage & Sewage | 38 | 4.10 | 2.47 |
| Traffic Congestion | Road Maintenance | 34 | 3.67 | 2.18 |
| Poorly Maintained Facilities | Parks & Recreation | 34 | 3.67 | 3.18 |
| Blocked Drains | Drainage & Sewage | 33 | 3.56 | 1.97 |

![Complaint frequency](../outputs/charts/complaint_frequency.png)

Services generating the most complaints overall:

| Public Service | Total Complaints | Top Complaint |
| --- | --- | --- |
| Road Maintenance | 160 | Potholes & Road Damage |
| Public Transportation | 124 | Infrequent Bus Service |
| Drainage & Sewage | 113 | Flooding During Rain |
| Public Safety (Police) | 102 | Slow Response Time |
| Street Lighting | 83 | Broken or Dark Streetlights |

### 3.2 Most valued services

Citizens were asked how important each service is. The services below are valued most.
Notice how some highly valued services are also rated poorly - these are the biggest gaps.

| Public Service | Avg Importance | Rated Important (%) | Avg Satisfaction |
| --- | --- | --- | --- |
| Fire & Emergency Services | 4.59 | 96.94 | 4.30 |
| Public Safety (Police) | 4.58 | 93.46 | 3.21 |
| Water Supply | 4.57 | 95.61 | 3.58 |
| Public Health Clinics | 4.38 | 91.23 | 3.22 |
| Road Maintenance | 4.25 | 83.94 | 2.26 |

![Service importance](../outputs/charts/service_importance.png)

### 3.3 Lowest-satisfaction services

| Public Service | Avg Satisfaction | Dissatisfied (%) | Avg Importance |
| --- | --- | --- | --- |
| Road Maintenance | 2.26 | 61.14 | 4.25 |
| Drainage & Sewage | 2.37 | 53.73 | 4.11 |
| Public Transportation | 2.76 | 39.35 | 3.90 |
| Street Lighting | 2.98 | 32.17 | 3.76 |
| Public Safety (Police) | 3.21 | 23.53 | 4.58 |

![Service satisfaction](../outputs/charts/service_satisfaction.png)

### 3.4 Services requiring immediate attention

| Public Service | Avg Importance | Avg Urgency | Avg Satisfaction | Priority Score | Priority Tier |
| --- | --- | --- | --- | --- | --- |
| Drainage & Sewage | 4.11 | 4.39 | 2.37 | 4.00 | Critical |
| Road Maintenance | 4.25 | 3.95 | 2.26 | 3.96 | Critical |
| Public Safety (Police) | 4.58 | 3.84 | 3.21 | 3.64 | High |
| Public Health Clinics | 4.38 | 3.54 | 3.22 | 3.49 | High |
| Street Lighting | 3.76 | 3.78 | 2.98 | 3.47 | High |
| Water Supply | 4.57 | 3.75 | 3.58 | 3.46 | High |
| Public Transportation | 3.90 | 3.04 | 2.76 | 3.38 | Medium |
| Waste Collection | 3.94 | 2.68 | 3.57 | 2.96 | Medium |
| Fire & Emergency Services | 4.59 | 2.57 | 4.30 | 2.83 | Medium |
| Parks & Recreation | 3.36 | 1.84 | 3.91 | 2.40 | Low |
| Public Libraries | 3.13 | 1.48 | 4.13 | 2.13 | Low |

![Service priority](../outputs/charts/service_priority.png)

![Priority matrix](../outputs/charts/priority_matrix.png)

### 3.5 Neighborhood comparison

| Neighborhood | Responses | Avg Satisfaction | Dissatisfied (%) | Complaint Rate (%) |
| --- | --- | --- | --- | --- |
| Eastgate | 200 | 2.62 | 48.00 | 81.00 |
| Old Mill | 153 | 2.79 | 41.83 | 70.59 |
| Riverside | 188 | 3.05 | 30.85 | 70.21 |
| Downtown | 239 | 3.32 | 25.52 | 59.83 |
| Lakeview | 171 | 3.41 | 19.88 | 55.56 |
| Pinecrest | 147 | 3.42 | 19.73 | 60.54 |
| Oak Hill | 194 | 3.56 | 16.49 | 53.09 |
| Maple Heights | 162 | 3.59 | 16.67 | 53.09 |

Lowest-rated neighborhood + service combinations (at least 8 responses):

| Neighborhood | Public Service | Responses | Avg Satisfaction | Avg Urgency |
| --- | --- | --- | --- | --- |
| Eastgate | Road Maintenance | 31 | 1.45 | 4.10 |
| Old Mill | Drainage & Sewage | 22 | 1.50 | 4.68 |
| Eastgate | Drainage & Sewage | 13 | 1.62 | 4.46 |
| Old Mill | Street Lighting | 8 | 1.88 | 4.12 |
| Old Mill | Road Maintenance | 16 | 1.94 | 3.81 |
| Eastgate | Public Transportation | 24 | 1.96 | 3.21 |
| Riverside | Road Maintenance | 25 | 2.00 | 3.96 |
| Downtown | Road Maintenance | 36 | 2.28 | 3.83 |

![Neighborhood comparison](../outputs/charts/neighborhood_comparison.png)

---

## 4. Recommendations

### 4.1 Immediate action (next 0-3 months)

#### Drainage & Sewage  (Critical - score 4.00)

*Evidence:* average satisfaction 2.37, 54% dissatisfied, importance 4.11, urgency 4.39. Top complaint: **Flooding During Rain** (42 complaints). Least satisfied area: **Old Mill** (1.50).

*Recommended actions:*
- Clear blocked drains and storm channels before the next rainy season, beginning in flood-prone areas.
- Commission a drainage-capacity study for neighborhoods with repeated flooding.
- Set up a sewage-leak hotline with a 48-hour response target.

#### Road Maintenance  (Critical - score 3.96)

*Evidence:* average satisfaction 2.26, 61% dissatisfied, importance 4.25, urgency 3.95. Top complaint: **Potholes & Road Damage** (71 complaints). Least satisfied area: **Eastgate** (1.45).

*Recommended actions:*
- Launch a 90-day pothole blitz that clears the existing backlog, starting with the worst neighborhoods.
- Publish a public repair tracker with a target fix time (e.g. 7 days for reported potholes).
- Re-time traffic signals on the busiest corridors and refresh faded road markings.

#### Public Safety (Police)  (High - score 3.64)

*Evidence:* average satisfaction 3.21, 24% dissatisfied, importance 4.58, urgency 3.84. Top complaint: **Slow Response Time** (44 complaints). Least satisfied area: **Eastgate** (2.40).

*Recommended actions:*
- Review dispatch and response times by neighborhood and set a public response-time target.
- Increase visible patrols in the areas and hours residents mention most, especially evenings.
- Create neighborhood-watch partnerships and a property-crime prevention campaign.

#### Public Health Clinics  (High - score 3.49)

*Evidence:* average satisfaction 3.22, 25% dissatisfied, importance 4.38, urgency 3.54. Top complaint: **Long Waiting Times** (30 complaints). Least satisfied area: **Eastgate** (2.60).

*Recommended actions:*
- Introduce online and phone appointment booking to cut waiting times.
- Add evening clinic hours and review staffing levels at the busiest clinics.
- Improve medicine stock tracking to avoid shortages.

#### Street Lighting  (High - score 3.47)

*Evidence:* average satisfaction 2.98, 32% dissatisfied, importance 3.76, urgency 3.78. Top complaint: **Broken or Dark Streetlights** (53 complaints). Least satisfied area: **Old Mill** (1.88).

*Recommended actions:*
- Run a one-time lighting audit and replace broken lights, switching to LED where possible.
- Add an easy 'report a dark light' option with a 5-day repair commitment.
- Extend lighting along walkways and bus stops that currently have none.

#### Water Supply  (High - score 3.46)

*Evidence:* average satisfaction 3.58, 15% dissatisfied, importance 4.57, urgency 3.75. Top complaint: **Low Water Pressure** (21 complaints). Least satisfied area: **Riverside** (3.00).

*Recommended actions:*
- Investigate evening pressure problems and upgrade weak pipe sections.
- Publish regular water-quality test results and give advance notice of planned outages.
- Audit billing and meter accuracy and set up a fast-track dispute process.


### 4.2 Neighborhood-focused actions

- **Eastgate** (avg 2.62; 48% dissatisfied): lowest-rated services are Road Maintenance (1.45) and Drainage & Sewage (1.62). Create a neighborhood action plan and hold a community meeting within 60 days.
- **Old Mill** (avg 2.79; 42% dissatisfied): lowest-rated services are Drainage & Sewage (1.50) and Street Lighting (1.88). Create a neighborhood action plan and hold a community meeting within 60 days.
- Use the hotspot table above to schedule **targeted crews** (for example, drain-clearing or
  pothole repair) in the exact neighborhoods where ratings are lowest.

### 4.3 Medium-term improvements (3-12 months)

Services in the Medium tier (Public Transportation, Waste Collection and Fire & Emergency Services) are not emergencies but still have clear
complaints. Examples of actions:

- **Public Transportation**: Increase off-peak frequency on the busiest routes and add buses at rush hour to reduce crowding.
- **Waste Collection**: Use GPS tracking of collection trucks to catch and quickly redo missed pickups.
- **Fire & Emergency Services**: Protect current performance: citizens rate this service highly and value it very much.

### 4.4 Protect what works

Parks & Recreation and Public Libraries score well and are lower priority. Keep funding stable, and use their practices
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
