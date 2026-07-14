# 🩸 BloodBridge

**A donor-matching prototype for haemophilia patients in Bangladesh.**

For people living with haemophilia and other bleeding disorders, finding a
compatible blood donor in time is a recurring emergency. In Bangladesh, that
search still mostly happens through frantic phone calls and social-media
posts. BloodBridge demonstrates how a simple, thoughtfully designed registry
can shorten it.

This project grew out of a webpage I built to raise awareness of haemophilia
and connect patients with blood donors, together with my volunteer work at the
Physically-challenged Development Foundation in Dhaka. This prototype turns
that idea into working software.

## What it does

- **Donor registry** – volunteers register once with their blood group,
  district (all 64 districts of Bangladesh) and last donation date (SQLite).
- **Matching engine** – for a patient request, donors are ranked by:
  1. medical compatibility (whole-blood ABO/Rh rules),
  2. exact blood-group match before merely-compatible match — so rare
     universal donors (O−) stay available for patients with no alternative,
  3. proximity (same district, then same division, then distance),
  4. eligibility (a donor needs at least 90 days of rest between whole-blood
     donations).
- **Coverage map** – an interactive map showing where registered donors are
  concentrated and which districts have no coverage at all.

## Run it

```bash
pip install -r requirements.txt
streamlit run app.py
```

The app starts with **150 synthetic donors** (see
`scripts/generate_seed_donors.py`) so the matching and the map can be
explored immediately. **Every donor in the demo data is fictional** — names,
phone numbers and donation dates are randomly generated.

Run the tests:

```bash
python -m pytest
```

## Design notes

- District coordinates in `data/districts.csv` are approximate centroids,
  used only for distance ranking and the coverage map.
- The scoring weights in `matching.py` are deliberately simple and
  transparent: in an emergency, the person calling down the ranked list must
  be able to understand *why* someone is at the top.
- Haemophilia patients often need factor concentrates or plasma rather than
  whole blood; a production system would model donation types explicitly.
  The prototype uses whole-blood compatibility as the foundation.

## Roadmap (what a real deployment would need)

- [ ] Donor identity and blood-group **verification** (hospital or blood-bank
      confirmation) instead of self-declaration
- [ ] Phone-number verification and **privacy controls** — contact details
      only revealed for an accepted request, with donor consent
- [ ] SMS notifications (most donors in rural districts are not on
      smartphones all day)
- [ ] Donation types: whole blood vs. plasma vs. platelet/factor support
- [ ] Bangla-language interface
- [ ] Request tracking, so a fulfilled request removes the patient from the
      call list automatically

## Why I built this

I study Computer Science Engineering (University of Pécs) after completing a
degree in Economics (University of Dhaka). I am interested in how data and
simple, honest algorithms can improve real decisions — here, literally, who
to call first when time matters most.

*Samia Tasnim · [GitHub](https://github.com/samiatasnim128) ·
[LinkedIn](https://www.linkedin.com/in/samia-tasnim-45b10023a/)*
