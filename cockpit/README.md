# China NEV cockpit & connected services intelligence

Independent applicant portfolio by Jin Ting. China market, reviewed 24 Dec 2026. Not affiliated with any OEM or research firm.

- **Interactive evidence dashboard:** <https://jin010128-cmd.github.io/nev-seat-market-insights/cockpit/>
- **Six-page research brief (English):** [China_NEV_Cockpit_Market_Intelligence.pdf](China_NEV_Cockpit_Market_Intelligence.pdf)
- **Data:** [`data/`](data/) · **SQL checks and outputs:** [`results/`](results/)

## Reproduce
Python 3.10+ (standard library only). Run from this `cockpit/` folder.
1. `python build_data.py` reconstructs the manually curated public-source CSVs.
2. `python analyze.py` runs SQL validation and produces coverage, price ladder, review queue, and self-contained `results/dashboard.html`. Open the latter locally in a browser.

## Data model
`models.csv` has one row per named model/document snapshot; launch and live dates are not interchangeable. `features.csv` defines ten feature types. `feature_evidence.csv` is a complete model × feature grid: S = explicitly standard in scope; A = capability documented, trim availability not verified; U = unconfirmed, not no. O (explicit option) and N (explicitly absent) are reserved for future records. `sources.csv` carries source URL, type, language and evidence limitations. `trim_prices.csv` contains verifiable price rows; `services.csv` separates service entitlement and price from equipment. All currency in CNY. Unknown price stays blank.
 
The 60 feature cells are research judgments, not sold vehicles. No sales-weighted technology penetration, take rate, supplier share, or causal price premium is claimed. Older launches are not treated as the latest version. Text-only extraction loses some configuration marks; these are A rather than assumed standard. Tesla China connectivity terms are taken from an indexed official excerpt and rechecked at each monthly update. Sources are not copied into the repository; all notes are paraphrases.

## Monthly refresh
Archive dated screenshots/official documents only if permitted; key records by model, market, trim, date and feature. Verify ambiguous trim applicability separately, then compare like-for-like snapshots and write change events rather than silently overwriting. Check source reachability, software rollout and subscription terms; require independent reviewer sign-off for external client data. Weekly QA output distinguishes missing evidence from absence.
