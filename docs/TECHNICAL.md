# Technical notes

## Run the notebooks

The code was tested with Python 3.13. From the root of the repository:

```
pip install -r requirements.txt
jupyter lab
```

Open the notebooks in `notebooks/` and run all the cells. The first takes a few seconds, the second about 6 minutes, most of it spent training the LightGBM models. The data is already in `data/`.

To check that everything works, compare these numbers:

| Check | Expected |
|---|---|
| Rows in the dataset | 1,069,314 |
| Months | 65, from April 2021 to August 2026 |
| Capture on the test, backlog first / 39-52 rule / Ridge | 32.5% / 39.3% / 46.5% |

## Rebuild the dataset (optional)

```
python scripts/01_download_rtt.py scripts/rtt_links.csv rtt_data
python scripts/02_build_panel.py rtt_data/csv data/panel_v2.csv.gz
```

The first script downloads the 65 monthly files listed in `rtt_links.csv`. The second drops the total rows, sums the organisations that pay for the care and groups the weekly columns into bands. NHS England sometimes revises or moves old files, so a rebuild can give slightly different numbers.

## The dataset

`data/panel_v2.csv.gz` has one row per month, hospital, specialty and type of count.

| Column | Meaning |
|---|---|
| `month` | Month of the count, for example `2026-08` |
| `region` | Code of the ICB |
| `provider`, `provider_name` | Hospital organisation |
| `specialty`, `specialty_name` | Medical specialty |
| `part` | Type of count: `Part_2` is the waiting list, `Part_3` new referrals, `Part_1A` and `Part_1B` completed treatments, `Part_2A` patients waiting with a decision to admit |
| `n_total` | Patients with a known start date |
| `n_w18` | Of these, waiting up to 18 weeks |
| `n_w26_39`, `n_w39_52` | Waiting 26 to 39 and 39 to 52 weeks |
| `n_gt52`, `n_gt78`, `n_gt104` | Waiting over 52, 78 and 104 weeks |
| `n_unknown` | Start date not known |
| `n_all` | Total in the original file |

`data/rtt_overview_timeseries.xlsx` is the official national series. The first notebook uses it to check the dataset. Our count of patients over 52 weeks is 2.75% higher in August 2026, because the monthly files include patients whose care is paid for by another UK country and the official series leaves them out.

## Method

| Choice | Value |
|---|---|
| Unit | One specialty in one hospital in one month, with at least 100 patients waiting (179,377 examples) |
| Target | Change in patients waiting over 52 weeks, three months later |
| Decision | Top 10% of the departments inside each ICB, rounded up |
| Metric | Capture: the share of the ICB's growth in long waits that falls in the chosen departments, averaged over ICBs and months |
| Validation | July 2023 to June 2025, used to choose the model |
| Test | July 2025 to May 2026, used once |
| Training | Repeated every month, only with outcomes already known at that date |
| Uncertainty | Block bootstrap over the test months, in blocks of three |

Capture on the validation months:

| Method | Capture |
|---|---|
| Ridge | 50.3% |
| LightGBM ranker | 50.1% |
| LightGBM regressor | 48.7% |
| 39-52 week rule | 38.3% |
| 18-52 week rule | 34.1% |
| Recent trend | 32.3% |
| Backlog first | 28.3% |
| Random | 10.9% |

The first three are within two points, so we chose the simplest. The LightGBM models were not run on the test months.

## File names used in the report

The report uses the original names of the files.

| In the report | In this repository |
|---|---|
| `WP1_EDA_NHS_RTT.ipynb` | `notebooks/01_exploration.ipynb` |
| `WP3_model_NHS_RTT_final.ipynb` | `notebooks/02_modelling.ipynb` |

The text of both notebooks was edited for this repository. Some of the first estimates of the exploration were removed because the final report replaces them. The section numbers of the second notebook also changed.
