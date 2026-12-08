# Vancouver Urban Safety Intelligence Platform

> **Where, When, and How Crime Shapes Vancouver**

A secure web application that turns ~894,000 publicly reported Vancouver
crime incidents into interactive charts, a privacy-safe neighbourhood map,
and honest machine learning — with role-based incident entry, CSV batch
import, and a one-toggle live-data simulation.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-app-FF4B4B?logo=streamlit&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-F7931E)
![SQLite](https://img.shields.io/badge/SQLite-storage-003B57?logo=sqlite&logoColor=white)
![tests](https://img.shields.io/badge/tests-122%20passing-2EA44F)

An applied research project combining data analytics, machine learning,
geospatial visualization, and cybersecurity to analyze publicly available
Vancouver crime data through a secure web application prototype.

**Course:** CSIS 4495, Section 002
**Instructor:** Padmapriya Arasanipalai Kandhadai
**Demo video:** [watch the mid-course demo](https://1drv.ms/v/c/2b77f5aa417bff14/IQANErsFLXTqRKVawKJ7sKr8AZLSr1EkSvNV6X1yZeSWZk8?e=9aOIn2)

## Screenshots

| Overview | Live-data toggle ON | Crime Map |
|---|---|---|
| ![Overview](screenshots/overview.png) | ![Live toggle](screenshots/overview-live-toggle.png) | ![Crime Map](screenshots/crime-map.png) |

| Machine Learning | Batch Import |
|---|---|
| ![Machine Learning](screenshots/machine-learning.png) | ![Batch Import](screenshots/batch-import.png) |

## Team

| Member | Role | GitHub |
|---|---|---|
| Jaismine Kaur (Team Lead) | Data Analytics | [@jaismine19](https://github.com/jaismine19) |
| Shashank Chaudhary | Cybersecurity | [@shashank632](https://github.com/shashank632) |

## Highlights

- **Honest machine learning** - classification trained on 2003-2024 and
  tested on 2025-2026 (a time-aware split, no leakage), with a
  most-common-type baseline; forecasts show their measured error instead of
  pretending to be perfect.
- **Privacy-safe mapping** - neighbourhood-level aggregation; raw incident
  locations are never plotted.
- **Secure incident entry** - login with PBKDF2-hashed passwords, RBAC,
  login lockout, session hardening, append-only audit log, input
  validation/sanitization, and parameterized SQL - plus CSV batch import
  with per-row rejection reporting.
- **Live-data simulation** - one sidebar toggle merges the entered
  incidents into every analysis page, clearly labelled, so the app can
  demonstrate how it behaves with live, changing data.
- **122 automated tests** across pipeline, stats, geo, clustering,
  forecast, classification, security, and database modules.

## Project Structure

```
F26_4495_S2_JaismineK/
├── Implementation/          # All code (per progress-report template)
│   ├── app/                 # Streamlit app (Home.py + 9 pages + utils/)
│   ├── scripts/             # Reproducible data pipeline scripts
│   ├── notebooks/           # Exploratory/statistical/ML notebooks
│   └── tests/               # pytest suite
├── data/
│   ├── raw/                 # Downloaded VPD dataset (gitignored)
│   └── processed/           # Cleaned data + quality summaries (gitignored)
├── docs/
│   ├── research/            # Dataset documentation, findings
│   └── security/            # Threat model, privacy review
├── DocumentsAndReports/     # Submitted progress reports (PDF)
└── worklogs/                # Individual work logs
```

## Setup

Requirements: Python 3.11 or newer, and an internet connection for the
one-time data download.

```bash
# 1. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 2. Install the dependencies
pip install -r requirements.txt

# 3. Download and prepare the VPD dataset (one time, from the repo root)
python Implementation/scripts/00_download_data.py   # download + extract raw data
python Implementation/scripts/01_inspect_data.py    # generate quality summary
python Implementation/scripts/02_clean_data.py      # clean data + write cleaning log
```

## Run the app

From the repository root:

```bash
streamlit run Implementation/app/Home.py
```

Then open the printed URL (usually http://localhost:8501).

- **Demo logins** for the Add Incident / Audit Log pages: `admin`,
  `analyst`, or `entry` (passwords are shown on the app's Security page).
- **Live-data simulation:** flip the sidebar toggle to merge the entered
  incidents into every analysis page.
- **Tests:** run the full suite with `pytest Implementation/tests/ -v`.
- **Step-by-step user instructions with screenshots:** see
  `DocumentsAndReports/UserInstructionsGuide.pdf` (also reproduced in the
  final report appendix).

## Current Progress

| Phase (per proposal) | Status |
|---|---|
| Sep 24-28: Proposal submitted | Complete |
| Sep 29-Oct 6: Data acquisition | Complete |
| Oct 7-12: Initial implementation | Complete |
| Oct 13-20: Analytics & security | Complete |
| Oct 21-28: Mid-course prototype | Complete |
| Oct 29-Nov 9: Database & Add Incident | Complete (pulled forward) |
| Nov 10-16: Progress report 2 + hardening | Complete |
| Nov 10-18: Testing | In progress |
| Nov 17-23: Progress report 3 | In progress |
| Nov 24-30: Progress report 4 + final check-in | In progress |
| Dec 1-7: Final report + implementation | In progress |
| Dec 9: Final presentation | In progress |

### Tech stack

| Layer | Technology |
|---|---|
| Web UI | Streamlit (multipage `st.navigation`) |
| Charts | Plotly (line/bar/heatmap) |
| Maps | Folium (Leaflet) on ESRI World Street Map tiles |
| Analytics | pandas, numpy, scipy (chi-square, k-means) |
| ML | Scikit-learn classification (Logistic Regression, Decision Tree, Random Forest, KNN vs most-common baseline; time-aware split; temporal vs temporal+geo feature experiments) + moving-average/seasonal-naive baseline forecast with MAE/RMSE |
| Data | VPD GeoDASH CSV pipeline (pandas) + SQLite (user-entered records) |
| Security | PBKDF2 password hashing, password policy, RBAC, login lockout, session hardening (fresh id + expiry), append-only audit log, input validation/sanitization, parameterized SQL, pip-audit dependency scanning |
| Testing | pytest (127 tests: pipeline, security, stats, geo, clustering, forecast, classification, db, security health) |

### Completed so far

- Reproducible Python environment (`requirements.txt`): pandas, numpy,
  matplotlib, plotly, streamlit, pytest, certifi, scipy, scikit-learn,
  folium, streamlit-folium
- VPD crime dataset downloaded (all neighbourhoods, all years: 928,362 rows
  as of the Oct 4, 2026 source update)
- Initial data quality inspection (see `data/processed/data_quality_summary.txt`)
- Data cleaning pipeline: 928,362 -> 893,851 rows (see `data/processed/cleaning_log.txt`)
- Dataset documentation (`docs/research/dataset_documentation.md`)
- Cybersecurity threat model v0.6 (`docs/security/threat_model.md`)
- Privacy review & data protection requirements (`docs/security/privacy_and_data_protection.md`)
- Reproducible download, inspection, and cleaning scripts (`Implementation/scripts/`)
- Streamlit app: Overview, Temporal Analysis, Statistical Analysis, Crime Map,
  Machine Learning, Add Incident, Security, Methodology, Security Activity
  dashboard, and Security Health dashboard pages
- End-to-end Add Incident feature: validated form (crime type, neighbourhood,
  date, hour, location, notes) -> SQLite (parameterized queries) -> RBAC +
  audit trail -> separate user-entries display (admins see all records,
  other roles only their own)
- Batch import: CSV upload on the Add Incident page (template download,
  up to 500 rows) - every row goes through the same allow-list, date, hour,
  and sanitization checks as the single form; invalid rows are reported with
  row numbers and reasons, valid rows are inserted in one transaction and
  written to the audit log
- Security Health dashboard: a live 0-100 security score computed from the
  threat-model controls (gauge + KPI cards + colour-coded checklist) with
  live failed-login and activity numbers read from the audit log
- Live-data simulation toggle: sidebar switch merges the manually added
  incidents into the public dataset for every analysis page (Overview,
  Temporal, Statistics, Crime Map, Machine Learning) so the app can
  demonstrate how it behaves with live, changing data; the simulation is
  clearly labelled, user rows carry SOURCE='user', and they have no
  coordinates so the map counts them per neighbourhood without placing them
- Crime Map: UTM-to-latlon conversion, privacy-safe neighbourhood aggregation,
  k-means crime-profile clustering, interactive folium map with hover/click
- Statistical Analysis: chi-square tests (type x season, type x day-of-week)
  with plain-English interpretations
- Machine Learning: honest 12-month forecast with moving-average and
  same-as-last-year baselines, MAE/RMSE evaluation
- Machine Learning: crime-type classification experiments - Logistic
  Regression, Decision Tree, Random Forest, and KNN against a most-common-type
  baseline; time-aware split (train <= 2024, test 2025-2026); temporal vs
  temporal+neighbourhood feature experiments (H3); confusion matrix and
  most-common mix-ups error analysis (`app/utils/classification.py`)
- Temporal Analysis page: filters plus hour-of-day, day-of-week, month,
  season charts, year x month heatmap, and automatic insights
- Exploratory data analysis notebook (`notebooks/01_exploratory_analysis.ipynb`)
- Temporal & pandemic analysis notebook (`notebooks/02_temporal_and_pandemic_analysis.ipynb`):
  crime-type hour patterns, redacted-timestamp finding, COVID comparison,
  seasonality and neighbourhood-change hypotheses
- Test suite: 127 tests passing (pipeline, security, stats, geo, clustering,
  forecast, classification, db) - run with `pytest Implementation/tests/ -v`
- Password policy: `validate_password_policy` helper in `app/utils/auth.py`
  (min length 8, letter + digit, common/breached-password deny-list, no
  username) with 7 dedicated tests
- Dependency scan: pip-audit run (Oct 29) - 41 vulnerabilities in certifi +
  pillow found and fixed; re-scan clean (see
  `docs/security/dependency_scan_report.md`)
- Session hardening: fresh random session id per login, 30-minute sliding
  expiry, logout clears the session (`app/utils/auth.py`)
- Manual security testing: 10 OWASP-style attack cases tested and documented
  (see `docs/security/security_testing_log.md`)

### Key data quality findings

- Missing year 2022 (2003-2021, 2023-2026)
- 34,511 duplicate rows
- 83,020 rows with zero coordinates
- 11 crime types, 24 neighbourhoods

## Reproduction

```bash
python Implementation/scripts/00_download_data.py   # download + extract raw data
python Implementation/scripts/01_inspect_data.py    # generate quality summary
python Implementation/scripts/02_clean_data.py      # clean data + write cleaning log
```

## Disclaimer

This is a research prototype. It is not an official crime-reporting system and
does not make policing decisions.
