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
