# Official peak demand forecasts for Ghana, 2011 to 2026: data and code

Data and code for the paper "Forecast Accuracy and Electricity Planning in Ghana: An Empirical Evaluation of Official Peak Demand Forecasts".

- Authors: Sandra Asia Mansuru and Patrick Kwabena Mensah, Department of Computer Science, University of Energy and Natural Resources, Sunyani, Ghana
- Contact: mansuru.s.asia@gmail.com
- Licence: code under the MIT Licence (`LICENSE`); compiled data under CC BY 4.0 (`data/LICENSE`)
- Paper: submitted to Utilities Policy; the DOI will be added after publication

## Data (`data/`)

All peaks are in megawatts. The system peak is the highest coincident load in the period, including exports and the load of VALCO. The figures were copied by hand from public documents of the Energy Commission and the Electricity Supply Plan committees. `source_documents.csv` lists each document with its address. The documents themselves are not included.

| File | Content |
|---|---|
| `monthly_system_peak_2016_2026.csv` | Actual monthly peak, January 2016 to September 2026 |
| `official_monthly_forecasts_2017_2026.csv` | Official monthly forecasts for ten years |
| `official_annual_forecasts_2011_2025.csv` | Official annual forecasts and actual annual peaks |
| `annual_peak_2000_2024.csv` | Annual system peak and domestic peak (2025 National Energy Statistical Bulletin, Table 3.6) |
| `load_shedding_months.csv` | Months with load shedding or load management in official documents |
| `conflicting_official_values.csv` | Other values given by official documents, used in a check |
| `peak_components_2024_2026.csv` | Domestic peak, exports and system peak from the market bulletins |
| `neuro_fuzzy_forecasts_2022_2026.csv` | Forecasts of the exploratory neuro-fuzzy correction |
| `source_documents.csv` | Source documents, addresses and access dates |

Main columns:

| Column | Meaning |
|---|---|
| `system_peak_MW` | Actual system peak. Empty for September and November 2024, which were not published |
| `model_input_MW` | Same as the actual peak, except for an estimate in those two months (domestic peak plus exports). The estimates are used only as model inputs and are never scored |
| `forecast_MW` | Official forecast |
| `issuer`, `case` | Document that issued the forecast, and its base or high case |
| `main_series` | True for the forecasts used in the main analysis |
| `source`, `note` | Document and page, and remarks on the value |

## Code (`code/`)

Python 3.15 was used, with the package versions in `requirements.txt`.

```
pip install -r requirements.txt
python run_all.py
```

The full run takes between 3 and 15 minutes, because the hybrid is refitted for every month and horizon. The tables are written to `results/`.

| Script | Part of the paper |
|---|---|
| `01_official_accuracy.py` | Sections 5.1 and 5.2, Tables 1 and 2 |
| `02_year_ahead_models.py` | Sections 5.3, 5.4 and 5.6, Table 3, Tables S1 and S3 to S5 |
| `03_hybrid.py` | Sections 5.5 and 5.6, Table 4, Table S6 |
| `04_figures.py` | Figures 2 and 3 (Figure 1 is a diagram) |
| `05_tables_from_saved_forecasts.py` | Tables 3 and 4 from the saved forecasts, without fitting |
| `common.py` | Data loading, models and tests |

## Reproducing the printed numbers

`paper_forecasts/` holds the forecasts behind the paper. Script 05 uses them and gives Tables 3 and 4 exactly as printed. When the models are fitted again, the Holt-Winters fit varies slightly from one run to the next, so the results that use it can differ in the last digits. The 95 % interval and the detection chances of script 02 are simulated and can differ by one or two percentage points.

The code of the neuro-fuzzy correction (Supplementary Section S3) is not included. Its forecasts are included and are scored by script 02, which covers the main analysis of that section.

## Design documents (`design/`)

These are the rules written before each analysis was run, kept without changes. They use earlier file names: `data/ghana/official_peak_forecasts_2017_2026.csv` is now `data/official_monthly_forecasts_2017_2026.csv`. "ST-AFC" is the neuro-fuzzy correction, and "H1" is the proposed hybrid.
