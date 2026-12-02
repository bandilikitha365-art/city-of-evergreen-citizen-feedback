"""
config.py
---------
Central place for every setting used in the project: file paths, the list of
neighborhoods and services, and the rules used to score priorities.

Beginner tip: if you want to change something (for example the number of
survey responses), this is the only file you need to edit.
"""

from pathlib import Path

# ----------------------------------------------------------------------------
# File paths
# ----------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "citizen_feedback_raw.csv"
CLEAN_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "citizen_feedback_clean.csv"
CHARTS_DIR = PROJECT_ROOT / "outputs" / "charts"
TABLES_DIR = PROJECT_ROOT / "outputs" / "tables"
REPORT_PATH = PROJECT_ROOT / "reports" / "final_insights_report.md"

# ----------------------------------------------------------------------------
# Synthetic data settings
# ----------------------------------------------------------------------------
RANDOM_SEED = 42          # same seed -> same dataset every time
N_RESPONSES = 1500        # number of survey responses to generate
SURVEY_START = "2026-09-01"
SURVEY_END = "2026-11-15"

# Neighborhoods: how many respondents live there (weight) and whether the
# neighborhood is generally happier (+) or unhappier (-) than average.
NEIGHBORHOODS = {
    "Downtown":      {"weight": 1.3, "sat_offset": +0.2},
    "Riverside":     {"weight": 1.0, "sat_offset": -0.1},
    "Oak Hill":      {"weight": 1.0, "sat_offset": +0.4},
    "Maple Heights": {"weight": 0.9, "sat_offset": +0.3},
    "Lakeview":      {"weight": 0.9, "sat_offset": +0.1},
    "Pinecrest":     {"weight": 0.8, "sat_offset": +0.2},
    "Eastgate":      {"weight": 1.1, "sat_offset": -0.5},
    "Old Mill":      {"weight": 0.9, "sat_offset": -0.4},
}

# Specific neighborhood + service problems baked into the synthetic data so the
# analysis has realistic "hotspots" to discover.
HOTSPOT_OFFSETS = {
    ("Eastgate", "Road Maintenance"): -0.6,
    ("Eastgate", "Public Transportation"): -0.5,
    ("Old Mill", "Drainage & Sewage"): -0.6,
    ("Old Mill", "Street Lighting"): -0.5,
    ("Riverside", "Drainage & Sewage"): -0.5,
    ("Oak Hill", "Parks & Recreation"): +0.3,
    ("Downtown", "Public Safety (Police)"): -0.3,
}

# Each service has:
#   usage        - how often it shows up in the survey
#   satisfaction - typical satisfaction (1-5)
#   importance   - typical importance (1-5)
#   urgency      - typical urgency (1-5)
#   complaints   - {category: (probability weight, typical citizen comment)}
#   praise       - positive comments used when the citizen has no complaint
SERVICES = {
    "Road Maintenance": {
        "usage": 1.3, "satisfaction": 2.3, "importance": 4.3, "urgency": 3.8,
        "complaints": {
            "Potholes & Road Damage": (0.42, "potholes on my street are damaging vehicles and repairs take forever"),
            "Slow Repair Response": (0.20, "I reported road damage weeks ago and nothing has been done"),
            "Traffic Congestion": (0.20, "traffic signals are badly timed and rush hour is gridlocked"),
            "Poor Road Markings": (0.18, "faded lane markings and missing signs make driving unsafe at night"),
        },
        "praise": ["the main roads were resurfaced nicely this year",
                   "crews fixed the pothole I reported within a few days"],
    },
    "Public Transportation": {
        "usage": 1.1, "satisfaction": 2.7, "importance": 4.0, "urgency": 3.2,
        "complaints": {
            "Infrequent Bus Service": (0.35, "buses come too rarely and I wait 40 minutes at off-peak times"),
            "Overcrowded Vehicles": (0.25, "buses are packed at rush hour and sometimes skip stops"),
            "Frequent Delays": (0.25, "buses are rarely on schedule so I am often late for work"),
            "Limited Route Coverage": (0.15, "there is no direct route to the hospital or industrial area"),
        },
        "praise": ["the new bus app makes planning trips much easier",
                   "drivers are friendly and the buses are clean"],
    },
    "Waste Collection": {
        "usage": 1.2, "satisfaction": 3.6, "importance": 3.9, "urgency": 3.0,
        "complaints": {
            "Missed Pickups": (0.40, "garbage was not collected on the scheduled day again"),
            "Illegal Dumping": (0.25, "people dump waste near the empty lot and it is never cleared"),
            "Overflowing Public Bins": (0.20, "public bins overflow and attract pests"),
            "Recycling Program Issues": (0.15, "the recycling pickup is confusing and inconsistent"),
        },
        "praise": ["collection is reliable and always on time",
                   "the recycling program is easy to follow"],
    },
    "Water Supply": {
        "usage": 1.1, "satisfaction": 3.5, "importance": 4.8, "urgency": 4.0,
        "complaints": {
            "Low Water Pressure": (0.30, "water pressure drops badly in the evening"),
            "Water Quality Concerns": (0.30, "the tap water sometimes looks cloudy and smells of chlorine"),
            "Service Outages": (0.25, "we had several unannounced water cuts this month"),
            "Billing Errors": (0.15, "my water bill was far higher than my actual usage"),
        },
        "praise": ["water supply is steady and the quality is good",
                   "the utility fixed a leak at my building very quickly"],
    },
    "Public Safety (Police)": {
        "usage": 1.1, "satisfaction": 3.2, "importance": 4.7, "urgency": 4.1,
        "complaints": {
            "Slow Response Time": (0.38, "police take too long to arrive when we call"),
            "Insufficient Patrols": (0.32, "I rarely see patrols in my area, especially at night"),
            "Property Crime Concerns": (0.30, "break-ins and car thefts are increasing in our area"),
        },
        "praise": ["officers were professional and responded promptly",
                   "I feel safe walking in my area thanks to regular patrols"],
    },
    "Fire & Emergency Services": {
        "usage": 0.7, "satisfaction": 4.3, "importance": 4.8, "urgency": 3.0,
        "complaints": {
            "Ambulance Delays": (0.50, "the ambulance took longer than expected to reach us"),
            "Outdated Equipment": (0.30, "the station near us seems to have outdated equipment"),
            "Poor Public Safety Education": (0.20, "there is little information on fire safety for residents"),
        },
        "praise": ["firefighters and paramedics were fast and caring",
                   "emergency response in our area is excellent"],
    },
    "Parks & Recreation": {
        "usage": 1.0, "satisfaction": 3.9, "importance": 3.4, "urgency": 2.0,
        "complaints": {
            "Poorly Maintained Facilities": (0.45, "playground equipment is broken and benches need repair"),
            "Lack of Green Space": (0.25, "our neighborhood needs more parks and trees"),
            "Safety & Cleanliness": (0.30, "the park is dirty and feels unsafe after dark"),
        },
        "praise": ["the parks are beautiful and great for families",
                   "weekend community events in the park are wonderful"],
    },
    "Street Lighting": {
        "usage": 0.9, "satisfaction": 2.9, "importance": 3.8, "urgency": 3.7,
        "complaints": {
            "Broken or Dark Streetlights": (0.60, "several streetlights on our road have been out for weeks"),
            "Slow Repair of Lights": (0.25, "reporting a faulty light takes ages to get fixed"),
            "Insufficient Coverage": (0.15, "whole sections of the walkway have no lighting at all"),
        },
        "praise": ["the new LED streetlights make our street feel safer",
                   "lighting around the main market is bright and well kept"],
    },
    "Public Libraries": {
        "usage": 0.7, "satisfaction": 4.2, "importance": 3.1, "urgency": 1.6,
        "complaints": {
            "Limited Opening Hours": (0.45, "the library closes too early for working people"),
            "Outdated Book Collection": (0.30, "the collection needs newer books and digital resources"),
            "Insufficient Study Space": (0.25, "it is hard to find a quiet seat during exam season"),
        },
        "praise": ["staff are helpful and the reading programs are great",
                   "the library is a calm, welcoming place for students"],
    },
    "Drainage & Sewage": {
        "usage": 1.0, "satisfaction": 2.4, "importance": 4.2, "urgency": 4.3,
        "complaints": {
            "Flooding During Rain": (0.40, "our street floods every time it rains heavily"),
            "Blocked Drains": (0.30, "drains near our house are blocked with debris for months"),
            "Sewage Odor & Leaks": (0.30, "there is a constant sewage smell and occasional leaks"),
        },
        "praise": ["drains in our area were cleaned before the monsoon",
                   "no flooding problems this year, good work"],
    },
    "Public Health Clinics": {
        "usage": 0.9, "satisfaction": 3.1, "importance": 4.5, "urgency": 3.6,
        "complaints": {
            "Long Waiting Times": (0.40, "I waited over three hours to see a doctor"),
            "Limited Appointments": (0.30, "it is very hard to book an appointment within a week"),
            "Staff & Medicine Shortages": (0.30, "the clinic often runs out of medicines and is short of staff"),
        },
        "praise": ["the doctors were kind and took time to explain",
                   "vaccination services at the clinic were quick and well organised"],
    },
}

# Alternative spellings that real survey data often contains. The cleaning
# step maps them back to the official service names above.
SERVICE_ALIASES = {
    "roads": "Road Maintenance",
    "road maint.": "Road Maintenance",
    "transit": "Public Transportation",
    "bus service": "Public Transportation",
    "garbage collection": "Waste Collection",
    "trash": "Waste Collection",
    "water": "Water Supply",
    "police": "Public Safety (Police)",
    "public safety": "Public Safety (Police)",
    "fire services": "Fire & Emergency Services",
    "parks": "Parks & Recreation",
    "street lights": "Street Lighting",
    "library": "Public Libraries",
    "drainage": "Drainage & Sewage",
    "sewage": "Drainage & Sewage",
    "health clinics": "Public Health Clinics",
}

# ----------------------------------------------------------------------------
# Analysis settings
# ----------------------------------------------------------------------------
# Priority Score (on a 1-5 scale) = weighted mix of three things:
#   importance      - how much citizens care about the service
#   urgency         - how urgently they want it fixed
#   dissatisfaction - (6 - satisfaction), so unhappy citizens raise the score
PRIORITY_WEIGHTS = {"importance": 0.30, "urgency": 0.30, "dissatisfaction": 0.40}

# (minimum score, tier name) - checked from top to bottom
PRIORITY_TIERS = [
    (3.80, "Critical"),
    (3.40, "High"),
    (2.80, "Medium"),
    (0.00, "Low"),
]

TIER_COLORS = {
    "Critical": "#C0392B",
    "High": "#E67E22",
    "Medium": "#F1C40F",
    "Low": "#27AE60",
}

DISSATISFIED_MAX = 2       # rating <= 2 counts as "dissatisfied"
SATISFIED_MIN = 4          # rating >= 4 counts as "satisfied"
MIN_HOTSPOT_RESPONSES = 8  # ignore neighborhood+service pairs with fewer responses

# Practical recommendations shown in the report for each service.
SERVICE_RECOMMENDATIONS = {
    "Road Maintenance": [
        "Launch a 90-day pothole blitz that clears the existing backlog, starting with the worst neighborhoods.",
        "Publish a public repair tracker with a target fix time (e.g. 7 days for reported potholes).",
        "Re-time traffic signals on the busiest corridors and refresh faded road markings.",
    ],
    "Public Transportation": [
        "Increase off-peak frequency on the busiest routes and add buses at rush hour to reduce crowding.",
        "Add live arrival information so riders can plan around delays.",
        "Review route coverage for under-served neighborhoods and key destinations such as clinics.",
    ],
    "Waste Collection": [
        "Use GPS tracking of collection trucks to catch and quickly redo missed pickups.",
        "Add bins and extra pickups at illegal-dumping hotspots, and enforce penalties.",
        "Send residents a simple recycling calendar by SMS or app.",
    ],
    "Water Supply": [
        "Investigate evening pressure problems and upgrade weak pipe sections.",
        "Publish regular water-quality test results and give advance notice of planned outages.",
        "Audit billing and meter accuracy and set up a fast-track dispute process.",
    ],
    "Public Safety (Police)": [
        "Review dispatch and response times by neighborhood and set a public response-time target.",
        "Increase visible patrols in the areas and hours residents mention most, especially evenings.",
        "Create neighborhood-watch partnerships and a property-crime prevention campaign.",
    ],
    "Fire & Emergency Services": [
        "Protect current performance: citizens rate this service highly and value it very much.",
        "Audit ambulance dispatch times and plan equipment replacement where stations are outdated.",
        "Run community fire-safety education programs.",
    ],
    "Parks & Recreation": [
        "Create a quarterly inspection schedule to repair playgrounds and benches.",
        "Improve cleanliness and lighting in parks to address safety concerns.",
        "Explore pocket parks and tree planting in neighborhoods with little green space.",
    ],
    "Street Lighting": [
        "Run a one-time lighting audit and replace broken lights, switching to LED where possible.",
        "Add an easy 'report a dark light' option with a 5-day repair commitment.",
        "Extend lighting along walkways and bus stops that currently have none.",
    ],
    "Public Libraries": [
        "Keep the service strong; consider longer evening and weekend hours.",
        "Expand digital resources and quiet study space during exam periods.",
    ],
    "Drainage & Sewage": [
        "Clear blocked drains and storm channels before the next rainy season, beginning in flood-prone areas.",
        "Commission a drainage-capacity study for neighborhoods with repeated flooding.",
        "Set up a sewage-leak hotline with a 48-hour response target.",
    ],
    "Public Health Clinics": [
        "Introduce online and phone appointment booking to cut waiting times.",
        "Add evening clinic hours and review staffing levels at the busiest clinics.",
        "Improve medicine stock tracking to avoid shortages.",
    ],
}
