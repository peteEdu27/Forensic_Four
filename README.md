## The Dallas Clearance Project
# GitHub Usernames: ddt240000, uxp230006, pja230002, nxl240008
# Repo Link: https://github.com/peteEdu27/Forensic_Four.git
# Team Name: Forensic_Four
# Team mates: Peter, Utsab, David, Noel

## Setup from zero

```bash
git clone https://github.com/peteEdu27/Forensic_Four.git
cd Forensic_Four
python -m venv .venv
source .venv/bin/activate      # Mac/Linux
.venv\Scripts\activate         # Windows
pip install -r requirements.txt
pytest
python -m src.get_data         # downloads both sources into data/
python -m src.fetch_city       # wk11: needs DALLAS_APP_TOKEN in .env -> data/case.db
python -m src.queries          # exports reports/city_by_year.csv + top_beats.csv (aggregate)
python -m src.series           # writes reports/dallas_series.csv + sanity checks
python -m src.charts           # writes reports/clearance_trend.png
python -m src.casemap          # writes reports/dallas_map.html + map_points.csv (year slider)
python -m src.get_census       # wk12: needs CENSUS_API_KEY in .env -> data/census_dallas.csv
python -m src.factor           # wk12: OLS -> reports/factor_ols.txt (see factor_writeup.md)
python -m src.predict          # wk13: 3 models -> reports/feature_importances.csv
python -m src.get_extra        # What-If outside data (FRED, no key) -> reports/fred_dallas.csv
streamlit run src/app.py       # wk14: the dashboard -> http://localhost:8501
```

## The dashboard (wk14)

`streamlit run src/app.py` from the repo root. Tabs, in briefing order: Overview (the hook), Series, Map, What-If, Model (the evidence),
What We Can't Claim (the honesty), Recommendations, Use & Next Steps (the handoff), then
Data Cleaning, Data Sources, Methodology as the appendix.
The app reads `reports/` and imports from `src/`; it rewrites nothing.

`data/case.db` is gitignored and needs `DALLAS_APP_TOKEN` to build, so the app does **not**
fetch it on startup. If it exists, the Map tab shows the busiest beats; if not, the tab says
how to build it and the rest of the app still runs. The Data Cleaning tab's city-vs-FBI table
works the same way. The Model tab works the same way for the
week-13 files (`reports/feature_importances.csv`, `reports/model_notes.md`).

## Repo layout

```
Forensic_Four/
├─ data/              # raw inputs (gitignored except .gitkeep)
├─ src/
│  ├─ __init__.py
│  ├─ app.py          # wk14: Streamlit dashboard (streamlit run src/app.py)
│  ├─ casemap.py      # wk10: folium map of WaPo cases -> dallas_map.html
│  ├─ charts.py       # wk10: matplotlib trend chart -> clearance_trend.png
│  ├─ cleaning.py     # the text and gap tables on the app's Data Cleaning tab
│  ├─ dashboard.py    # wk14: what-if + metric-row numbers for app.py (no streamlit)
│  ├─ factor.py       # wk12: clearance ~ poverty rate OLS + lag-1 (statsmodels)
│  ├─ fetch_city.py   # wk11: Dallas OpenData murder incidents -> data/case.db
│  ├─ get_census.py   # wk12: Census ACS 1-year, Dallas city, one row per year
│  ├─ get_data.py     # wk9: downloads MAP + WaPo into data/
│  ├─ intake.py       # parse_row, load_cases
│  ├─ models.py       # the Case class
│  ├─ patterns.py     # regex extractors
│  ├─ predict.py      # wk13: logistic, tree, MLP vs. baseline (WaPo cases)
│  ├─ queries.py      # wk11: SQL against data/case.db (top_beats, murders_by_year for the app)
│  ├─ series.py       # wk9: Dallas clearance-by-year series
│  └─ sources.py      # the text on the app's Data Sources tab
├─ tests/
└─ reports/           # outputs: CSVs, charts, maps
```

## Data sources

Raw files live in `data/` and are gitignored; `python -m src.get_data` rebuilds them.
Aggregate analysis only. Victim names are dropped on load. See [reports/SOURCES.md](reports/SOURCES.md).

- Murder Accountability Project, UCR homicide and clearance data (UCR65_25), murderdata.org, accessed 2026-10-28.
- The Washington Post, Unsolved Homicide Database, github.com/washingtonpost/data-homicides, 2018. CC BY-NC-SA 4.0.
