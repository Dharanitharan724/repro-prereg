# Reproducible Research: Study Time & Final Grade (Preregistered)

Internship task 02 – Reproducible Research Question & Analysis Preregistration (RabTech Academy).

## Deliverables
| Expected proof | Location |
|---|---|
| Preregistration document | [`PREREGISTRATION.md`](PREREGISTRATION.md) |
| Reproducible research repository | this repo |
| Environment lockfile | [`requirements.lock.txt`](requirements.lock.txt) |
| Synthetic pipeline test | [`tests/`](tests), [`reports/synthetic_pipeline_test.txt`](reports/synthetic_pipeline_test.txt) |

## Structure
```
config/      machine-readable analysis plan
data/raw/        original data (never edited)   data/interim/   data/processed/
notebooks/   exploration (post-registration only)
reports/     figures, test logs, deviations
src/         pipeline.py, make_synthetic.py
tests/       synthetic-fixture tests and output contracts
```

## Reproduce
```bash
python -m venv .venv && source .venv/bin/activate   # Python 3.12
pip install -r requirements.lock.txt
make test                       # data-blind synthetic check
# download student-mat.csv from UCI into data/raw/ (see data/raw/README.md)
make run                        # real-data analysis
```

## Task 03
Notebook: [`notebooks/03_statistical_hypothesis_testing.ipynb`](notebooks/03_statistical_hypothesis_testing.ipynb) (normality tests, t-test / Mann-Whitney, one-way and two-way ANOVA with Tukey HSD, plots, findings).

## Task 04
Notebook: [`notebooks/04_pca_kmeans_clustering.ipynb`](notebooks/04_pca_kmeans_clustering.ipynb) (PCA scree plot, K-Means elbow + silhouette, 2D/3D cluster plots).

## Task 05
Notebook: [`notebooks/05_time_series_forecasting.ipynb`](notebooks/05_time_series_forecasting.ipynb) (decomposition, ADF, ARIMA/SARIMA, MAPE/RMSE, 30-day forecast). Data: `data/raw/daily-demand-series.csv`; forecast table: `reports/forecast_30day.csv`.

## Task 06 (Capstone)
- Report (PDF): [`reports/Capstone_Report.pdf`](reports/Capstone_Report.pdf)
- Workflow notebook: [`notebooks/06_capstone_modeling.ipynb`](notebooks/06_capstone_modeling.ipynb)
- Report generator: `src/build_report.py`; results: `reports/capstone_results.json`; figures: `reports/figures/`
