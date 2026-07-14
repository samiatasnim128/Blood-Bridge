"""Generate a synthetic donor list for demonstrating BloodBridge.

Every donor in seed_donors.csv is fictional. Names are combined at random
from common Bangladeshi first and family names, phone numbers use the
reserved-looking 01500 prefix, and donation dates are drawn at random.
Run this script to regenerate the file:

    python scripts/generate_seed_donors.py
"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)  # deterministic output so the demo data is reproducible

BASE_DIR = Path(__file__).resolve().parents[1]
OUT = BASE_DIR / "data" / "seed_donors.csv"

FIRST_NAMES = [
    "Rahim", "Karim", "Ayesha", "Fatima", "Sabbir", "Nusrat", "Tanvir",
    "Mahmud", "Sadia", "Rafiq", "Jannat", "Hasan", "Mim", "Arif", "Sultana",
    "Imran", "Farhana", "Shakil", "Rumana", "Naim", "Taslima", "Fahim",
    "Sharmin", "Rasel", "Nadia", "Mehedi", "Shanta", "Asif", "Popy", "Sohel",
]
LAST_NAMES = [
    "Ahmed", "Hossain", "Islam", "Rahman", "Akter", "Khan", "Chowdhury",
    "Begum", "Uddin", "Sarkar", "Mia", "Khatun", "Ali", "Bhuiyan", "Das",
]

# Approximate ABO/Rh distribution in Bangladesh: Rh-negative groups are rare,
# which is exactly why a registry like this matters.
BLOOD_GROUP_WEIGHTS = {
    "B+": 34, "O+": 30, "A+": 21, "AB+": 9,
    "B-": 2, "O-": 2, "A-": 1, "AB-": 1,
}

N_DONORS = 150
TODAY = date(2026, 7, 1)  # fixed reference date, keeps the demo stable


def main():
    districts = []
    with open(BASE_DIR / "data" / "districts.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            districts.append(row["district"])
    # Big cities have more registered donors, mirroring real registries.
    weights = [8 if d in ("Dhaka", "Chattogram") else 3 if d in ("Khulna", "Rajshahi", "Sylhet", "Barishal", "Rangpur", "Mymensingh") else 1 for d in districts]

    groups = list(BLOOD_GROUP_WEIGHTS.keys())
    group_weights = list(BLOOD_GROUP_WEIGHTS.values())

    rows = []
    for i in range(N_DONORS):
        name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
        phone = f"01500-{random.randint(0, 999999):06d}"
        blood_group = random.choices(groups, weights=group_weights, k=1)[0]
        district = random.choices(districts, weights=weights, k=1)[0]
        # ~25% of donors have never donated; the rest donated in the last 400 days.
        if random.random() < 0.25:
            last_donation = ""
        else:
            last_donation = (TODAY - timedelta(days=random.randint(10, 400))).isoformat()
        rows.append([name, phone, blood_group, district, last_donation])

    with open(OUT, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["name", "phone", "blood_group", "district", "last_donation"])
        writer.writerows(rows)
    print(f"wrote {len(rows)} synthetic donors to {OUT}")


if __name__ == "__main__":
    main()
