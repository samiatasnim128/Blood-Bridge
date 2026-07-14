from datetime import date

import pandas as pd
import pytest

import matching


@pytest.fixture
def districts():
    df = pd.DataFrame(
        [
            {"district": "Dhaka", "division": "Dhaka", "lat": 23.81, "lon": 90.41},
            {"district": "Gazipur", "division": "Dhaka", "lat": 23.99, "lon": 90.42},
            {"district": "Chattogram", "division": "Chattogram", "lat": 22.36, "lon": 91.78},
        ]
    )
    return df.set_index("district")


def test_universal_recipient_accepts_everyone():
    for group in matching.BLOOD_GROUPS:
        assert matching.can_donate_to(group, "AB+")


def test_o_negative_only_accepts_o_negative():
    assert matching.can_donate_to("O-", "O-")
    for group in matching.BLOOD_GROUPS:
        if group != "O-":
            assert not matching.can_donate_to(group, "O-")


def test_rh_negative_cannot_receive_rh_positive():
    assert not matching.can_donate_to("B+", "B-")
    assert not matching.can_donate_to("A+", "A-")


def test_eligibility_rest_period():
    today = date(2026, 7, 1)
    assert not matching.is_eligible("2026-04-15", today)  # 77 days – too soon
    assert matching.is_eligible("2026-04-02", today)      # exactly 90 days
    assert matching.is_eligible(None, today)              # never donated
    assert matching.is_eligible("", today)                # empty string from CSV


def test_incompatible_donor_scores_none(districts):
    donor = {"blood_group": "A+", "district": "Dhaka", "last_donation": None}
    patient = {"blood_group": "B+", "district": "Dhaka"}
    assert matching.score_donor(donor, patient, districts) is None


def test_ranking_prefers_exact_match_and_proximity(districts):
    today = date(2026, 7, 1)
    donors = pd.DataFrame(
        [
            # exact group, same district, eligible -> best
            {"name": "best", "blood_group": "B+", "district": "Dhaka", "last_donation": None},
            # compatible group (O+), neighbouring district in the same division, eligible
            {"name": "compatible", "blood_group": "O+", "district": "Gazipur", "last_donation": None},
            # exact group but other division, eligible
            {"name": "far", "blood_group": "B+", "district": "Chattogram", "last_donation": None},
            # exact group, same district, but rested only 30 days
            {"name": "resting", "blood_group": "B+", "district": "Dhaka", "last_donation": "2026-06-01"},
            # incompatible – must not appear at all
            {"name": "wrong_group", "blood_group": "AB+", "district": "Dhaka", "last_donation": None},
        ]
    )
    patient = {"blood_group": "B+", "district": "Dhaka"}
    ranked = matching.rank_donors(donors, patient, districts, today)

    assert list(ranked["name"]) == ["best", "resting", "compatible", "far"]
    assert "wrong_group" not in set(ranked["name"])
    assert not ranked[ranked["name"] == "resting"]["eligible"].iloc[0]
