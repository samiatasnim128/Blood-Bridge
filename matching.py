"""Blood-group compatibility and donor ranking logic for BloodBridge."""

import math
from datetime import date, datetime

# Whole-blood compatibility: recipient blood group -> groups that can donate to them.
COMPATIBLE_DONORS = {
    "O-":  {"O-"},
    "O+":  {"O-", "O+"},
    "A-":  {"O-", "A-"},
    "A+":  {"O-", "O+", "A-", "A+"},
    "B-":  {"O-", "B-"},
    "B+":  {"O-", "O+", "B-", "B+"},
    "AB-": {"O-", "A-", "B-", "AB-"},
    "AB+": {"O-", "O+", "A-", "A+", "B-", "B+", "AB-", "AB+"},
}

BLOOD_GROUPS = list(COMPATIBLE_DONORS.keys())

# A donor should rest at least this many days between whole-blood donations.
MIN_REST_DAYS = 90


def can_donate_to(donor_group: str, recipient_group: str) -> bool:
    return donor_group in COMPATIBLE_DONORS[recipient_group]


def days_since_donation(last_donation, today=None):
    """last_donation is an ISO date string ('YYYY-MM-DD'); empty/None means never donated."""
    if last_donation is None or str(last_donation).strip() in ("", "nan", "None"):
        return None
    today = today or date.today()
    last = datetime.strptime(str(last_donation)[:10], "%Y-%m-%d").date()
    return (today - last).days


def is_eligible(last_donation, today=None) -> bool:
    days = days_since_donation(last_donation, today)
    return days is None or days >= MIN_REST_DAYS


def haversine_km(lat1, lon1, lat2, lon2):
    """Great-circle distance between two points, in kilometres."""
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def score_donor(donor, patient, districts, today=None):
    """Score one donor for a patient request.

    Exact blood-group matches score higher than merely compatible ones, so that
    rare universal donors (especially O-) are kept available for patients who
    have no other option. Same-district donors are preferred because in an
    emergency the donor has to physically reach the patient.

    Returns None for incompatible donors, otherwise a dict with the score,
    eligibility flag and distance in km (used as a tie-breaker).
    """
    if not can_donate_to(donor["blood_group"], patient["blood_group"]):
        return None

    score = 0.0
    score += 3.0 if donor["blood_group"] == patient["blood_group"] else 2.0

    d_row = districts.loc[donor["district"]]
    p_row = districts.loc[patient["district"]]
    if donor["district"] == patient["district"]:
        score += 3.0
    elif d_row["division"] == p_row["division"]:
        score += 2.0

    eligible = is_eligible(donor.get("last_donation"), today)
    if eligible:
        score += 1.0

    dist = haversine_km(d_row["lat"], d_row["lon"], p_row["lat"], p_row["lon"])
    return {"score": score, "eligible": eligible, "distance_km": round(dist, 1)}


def rank_donors(donors_df, patient, districts, today=None):
    """Return all compatible donors sorted by score (desc), then distance (asc)."""
    import pandas as pd

    rows = []
    for _, donor in donors_df.iterrows():
        result = score_donor(donor, patient, districts, today)
        if result is None:
            continue
        row = donor.to_dict()
        row.update(result)
        rows.append(row)

    ranked = pd.DataFrame(rows)
    if ranked.empty:
        return ranked
    return ranked.sort_values(
        ["score", "distance_km"], ascending=[False, True]
    ).reset_index(drop=True)
