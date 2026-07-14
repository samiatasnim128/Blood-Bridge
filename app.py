"""BloodBridge – a donor-matching prototype for haemophilia patients in Bangladesh.

Run with:  streamlit run app.py
"""

from datetime import date
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

import db
import matching

st.set_page_config(page_title="BloodBridge", page_icon="🩸", layout="wide")


@st.cache_resource
def get_conn():
    return db.init_db()


@st.cache_data
def load_districts():
    districts = pd.read_csv(Path(__file__).parent / "data" / "districts.csv")
    return districts.set_index("district")


conn = get_conn()
districts = load_districts()
district_names = sorted(districts.index)

st.sidebar.title("🩸 BloodBridge")
page = st.sidebar.radio(
    "Menu", ["About", "Find donors", "Register as a donor", "Coverage map"]
)
st.sidebar.markdown("---")
st.sidebar.caption(
    "Prototype with **synthetic demo data** – every donor shown is fictional. "
    "Built by Samia Tasnim."
)

if page == "About":
    st.title("BloodBridge")
    st.subheader("Connecting haemophilia patients with blood donors, faster.")
    st.markdown(
        """
For people living with haemophilia and other bleeding disorders, finding a
compatible blood donor in time is a recurring emergency. In Bangladesh the
search still mostly happens through phone calls and social-media posts.

**BloodBridge** is a prototype that shows how a simple, well-designed registry
can shorten that search:

1. **Volunteers register once** with their blood group, district and last
   donation date.
2. **A patient (or hospital) posts a request** with the required blood group
   and location.
3. **The matching engine ranks donors** by medical compatibility, proximity
   and donation eligibility (90-day rest rule), so the most promising contacts
   are called first – and rare donors such as O− are protected for the
   patients who truly have no alternative.

This project grew out of a webpage I built earlier to raise awareness of
haemophilia and connect patients with donors, and my volunteer work with the
Physically-challenged Development Foundation. It is intentionally a prototype:
see the roadmap in the README for what a real deployment would need.
        """
    )

elif page == "Find donors":
    st.title("Find compatible donors")
    col1, col2 = st.columns(2)
    with col1:
        blood_group = st.selectbox("Patient's blood group", matching.BLOOD_GROUPS, index=3)
    with col2:
        district = st.selectbox(
            "Patient's district", district_names, index=district_names.index("Dhaka")
        )

    if st.button("Search", type="primary"):
        donors = db.all_donors(conn)
        patient = {"blood_group": blood_group, "district": district}
        ranked = matching.rank_donors(donors, patient, districts)

        if ranked.empty:
            st.warning("No compatible donors registered yet for this blood group.")
        else:
            eligible_now = ranked[ranked["eligible"]]
            st.success(
                f"{len(ranked)} compatible donors found – "
                f"{len(eligible_now)} eligible to donate today."
            )
            show = ranked[
                ["name", "blood_group", "district", "phone",
                 "last_donation", "eligible", "distance_km", "score"]
            ].rename(columns={"distance_km": "distance (km)"})
            st.dataframe(show, use_container_width=True, hide_index=True)
            st.caption(
                "Ranking: exact blood-group match > compatible match, "
                "same district > same division, eligible donors first, "
                "then nearest distance."
            )

elif page == "Register as a donor":
    st.title("Register as a donor")
    with st.form("register"):
        name = st.text_input("Full name")
        phone = st.text_input("Phone number")
        blood_group = st.selectbox("Blood group", matching.BLOOD_GROUPS)
        district = st.selectbox("District", district_names)
        donated_before = st.checkbox("I have donated blood before")
        last_donation = None
        if donated_before:
            last_donation = st.date_input(
                "Date of last donation", value=date.today(), max_value=date.today()
            )
        submitted = st.form_submit_button("Register")

    if submitted:
        if not name.strip() or not phone.strip():
            st.error("Please fill in your name and phone number.")
        else:
            db.add_donor(
                conn, name.strip(), phone.strip(), blood_group, district,
                last_donation.isoformat() if last_donation else None,
            )
            st.success(f"Thank you, {name.split()[0]}! You are now registered.")
            if last_donation and not matching.is_eligible(last_donation.isoformat()):
                days = matching.MIN_REST_DAYS - matching.days_since_donation(
                    last_donation.isoformat()
                )
                st.info(f"You will be shown as eligible again in {days} days.")

elif page == "Coverage map":
    st.title("Donor coverage across Bangladesh")
    donors = db.all_donors(conn)
    counts = donors.groupby("district").size().rename("donors").reset_index()
    map_df = counts.merge(
        districts.reset_index(), on="district", how="right"
    ).fillna({"donors": 0})

    fig = px.scatter_geo(
        map_df,
        lat="lat",
        lon="lon",
        size=map_df["donors"] + 1,
        color="donors",
        hover_name="district",
        hover_data={"division": True, "donors": True, "lat": False, "lon": False},
        color_continuous_scale="Reds",
        fitbounds="locations",
    )
    fig.update_layout(margin=dict(l=0, r=0, t=0, b=0), height=560)
    st.plotly_chart(fig, use_container_width=True)

    gaps = map_df[map_df["donors"] == 0]
    st.metric("Districts with no registered donor", f"{len(gaps)} / 64")
    if not gaps.empty:
        st.caption("Coverage gaps: " + ", ".join(sorted(gaps["district"])))
