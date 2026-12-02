"""
generate_data.py
----------------
Creates a realistic *synthetic* citizen feedback survey for the City of Evergreen.

Why synthetic?  Real survey data is not available, so we simulate it. The
simulation follows simple, realistic rules (for example: roads and drainage
are unpopular, fire services are loved, Eastgate and Old Mill are less happy).

The file is saved on purpose with some "messy" problems - duplicates, typos in
names, missing values, impossible ratings - so that the cleaning step
(clean_data.py) has real work to do, just like with real-world data.

Run on its own:  python -m src.generate_data
"""

import random

import numpy as np
import pandas as pd

from . import config

COLUMNS = [
    "Citizen ID", "Neighborhood", "Public Service", "Complaint Category",
    "Satisfaction Rating", "Service Importance", "Urgency Rating",
    "Citizen Feedback", "Survey Date",
]

NO_COMPLAINT = "No Complaint"

# Sentence openers that match the satisfaction rating.
OPENERS_NEGATIVE = {
    1: ["Completely unacceptable:", "I am extremely frustrated:", "This is a serious problem:"],
    2: ["Very disappointed:", "I'm not happy:", "Honestly poor service:"],
    3: ["Needs improvement:", "It's okay but", "Average at best:"],
    4: ["Generally good, but", "Fairly happy overall, although"],
    5: ["Great overall, but", "Very happy, although"],
}
OPENERS_POSITIVE = {
    4: ["Satisfied:", "Pretty good:", "Happy with this service:"],
    5: ["Excellent!", "Very happy:", "Outstanding:"],
}
CLOSERS_STRONG = ["Please act soon.", "This affects my family every day.",
                  "The city must prioritise this.", "", ""]
CLOSERS_MILD = ["Hoping to see improvement.", "Thank you for asking us.", "", "", ""]


def _clip_round(value, low=1, high=5):
    """Round a number to the nearest whole rating and keep it between 1 and 5."""
    return int(min(high, max(low, round(value))))


def _build_feedback(rng, rating, service, category, neighborhood):
    """Write a short, realistic free-text comment for one response."""
    info = config.SERVICES[service]

    if category == NO_COMPLAINT:
        if rating >= 4:
            opener = rng.choice(OPENERS_POSITIVE[rating])
            text = f"{opener} {rng.choice(info['praise'])}."
        else:
            text = "Service is acceptable, though it could be better."
    else:
        phrase = info["complaints"][category][1]
        opener = rng.choice(OPENERS_NEGATIVE[rating])
        closer = rng.choice(CLOSERS_STRONG if rating <= 2 else CLOSERS_MILD)
        text = f"{opener} {phrase}. {closer}".strip()

    # Sometimes citizens mention where they live
    if rng.random() < 0.25:
        text += f" ({neighborhood} resident)"
    return text


def _generate_clean_responses(rng_np, rng_py):
    """Create the 'perfect' dataset before any mess is added."""
    hoods = list(config.NEIGHBORHOODS)
    hood_p = np.array([config.NEIGHBORHOODS[h]["weight"] for h in hoods])
    hood_p = hood_p / hood_p.sum()

    services = list(config.SERVICES)
    svc_p = np.array([config.SERVICES[s]["usage"] for s in services])
    svc_p = svc_p / svc_p.sum()

    complaint_chance = {1: 1.0, 2: 0.98, 3: 0.90, 4: 0.35, 5: 0.12}

    start = pd.Timestamp(config.SURVEY_START)
    n_days = (pd.Timestamp(config.SURVEY_END) - start).days

    rows = []
    for i in range(1, config.N_RESPONSES + 1):
        hood = rng_np.choice(hoods, p=hood_p)
        service = rng_np.choice(services, p=svc_p)
        info = config.SERVICES[service]

        # Satisfaction depends on the service, the neighborhood, and any hotspot
        mean_sat = (info["satisfaction"]
                    + config.NEIGHBORHOODS[hood]["sat_offset"]
                    + config.HOTSPOT_OFFSETS.get((hood, service), 0.0))
        satisfaction = _clip_round(rng_np.normal(mean_sat, 0.95))

        importance = _clip_round(rng_np.normal(info["importance"], 0.75))
        # Unhappy citizens tend to feel the problem is more urgent
        urgency = _clip_round(rng_np.normal(info["urgency"] + 0.3 * (3 - satisfaction), 0.85))

        # Decide whether this citizen has a complaint, and which one
        if rng_np.random() < complaint_chance[satisfaction]:
            cats = list(info["complaints"])
            weights = np.array([info["complaints"][c][0] for c in cats])
            category = rng_np.choice(cats, p=weights / weights.sum())
        else:
            category = NO_COMPLAINT

        rows.append({
            "Citizen ID": f"CIT-{i:04d}",
            "Neighborhood": hood,
            "Public Service": service,
            "Complaint Category": category,
            "Satisfaction Rating": satisfaction,
            "Service Importance": importance,
            "Urgency Rating": urgency,
            "Citizen Feedback": _build_feedback(rng_py, satisfaction, service, category, hood),
            "Survey Date": (start + pd.Timedelta(days=int(rng_np.integers(0, n_days + 1)))).strftime("%Y-%m-%d"),
        })
    return pd.DataFrame(rows, columns=COLUMNS)


def _add_realistic_mess(df, rng_np, rng_py):
    """Add the kinds of problems found in real survey exports."""
    df = df.copy()
    n = len(df)

    # Ratings become 'object' columns so they can hold text such as "N/A"
    for col in ["Satisfaction Rating", "Service Importance", "Urgency Rating"]:
        df[col] = df[col].astype(object)

    # 1) Inconsistent text: extra spaces and upper/lower case
    def scramble(text):
        style = rng_py.choice(["lower", "upper", "spaces"])
        if style == "lower":
            return text.lower()
        if style == "upper":
            return text.upper()
        return f"  {text} "

    for idx in rng_np.choice(n, size=int(n * 0.08), replace=False):
        df.at[idx, "Neighborhood"] = scramble(df.at[idx, "Neighborhood"])
    for idx in rng_np.choice(n, size=int(n * 0.08), replace=False):
        df.at[idx, "Public Service"] = scramble(df.at[idx, "Public Service"])

    # 2) Alternative names for services (e.g. "Police" instead of "Public Safety (Police)")
    aliases_by_service = {}
    for alias, canonical in config.SERVICE_ALIASES.items():
        aliases_by_service.setdefault(canonical, []).append(alias)
    for idx in rng_np.choice(n, size=int(n * 0.04), replace=False):
        canonical = df.at[idx, "Public Service"].strip()
        if canonical in aliases_by_service:
            df.at[idx, "Public Service"] = rng_py.choice(aliases_by_service[canonical]).title()

    # 3) Missing values
    def blank(col, count):
        for idx in rng_np.choice(n, size=count, replace=False):
            df.at[idx, col] = np.nan

    blank("Satisfaction Rating", 25)
    blank("Service Importance", 20)
    blank("Urgency Rating", 20)
    blank("Citizen Feedback", 50)
    blank("Neighborhood", 8)
    blank("Complaint Category", 15)

    # 4) Impossible or non-numeric ratings
    for idx in rng_np.choice(n, size=8, replace=False):
        df.at[idx, "Satisfaction Rating"] = rng_py.choice([0, 6, 9, -1])
    for idx in rng_np.choice(n, size=6, replace=False):
        df.at[idx, "Service Importance"] = rng_py.choice([7, 0, 10])
    for idx in rng_np.choice(n, size=5, replace=False):
        df.at[idx, "Satisfaction Rating"] = "N/A"

    # 5) Duplicate rows (the same submission sent twice)
    dupes = df.sample(n=30, random_state=config.RANDOM_SEED)
    df = pd.concat([df, dupes], ignore_index=True)
    return df.sample(frac=1, random_state=config.RANDOM_SEED).reset_index(drop=True)


def generate_dataset(save=True):
    """Build the synthetic raw survey and (optionally) save it as CSV."""
    rng_np = np.random.default_rng(config.RANDOM_SEED)
    rng_py = random.Random(config.RANDOM_SEED)

    tidy = _generate_clean_responses(rng_np, rng_py)
    messy = _add_realistic_mess(tidy, rng_np, rng_py)

    if save:
        config.RAW_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
        messy.to_csv(config.RAW_DATA_PATH, index=False)
        print(f"[generate] Saved {len(messy):,} raw rows -> {config.RAW_DATA_PATH}")
    return messy


if __name__ == "__main__":
    generate_dataset()
