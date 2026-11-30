# Analysis Preregistration

**Title:** Weekly study time and final mathematics grade among secondary-school students
**Author:** Dharanitharan · **Date locked:** 30 Nov 2026 · **Status:** Registered before any outcome analysis on real data
**Template:** RabTech Academy – Analysis preregistration template (Reproducible Research Question & Analysis Preregistration)

## 1. Research question
Is a higher self-reported weekly study time associated with a higher final mathematics grade (G3) among Portuguese secondary-school students, after adjusting for prior failures, absences, age, sex and school?

## 2. Dataset
UCI Machine Learning Repository, *Student Performance* (Cortez & Silva, 2008), file `student-mat.csv` (395 rows, `;`-separated). Not yet analysed; only the schema/codebook was read. Raw file is stored unmodified in `data/raw/`.

## 3. PICO-O framing
| Element | Definition |
|---|---|
| Population | Students in two Portuguese secondary schools (GP, MS), maths course |
| Exposure | `studytime`: 1 (<2 h), 2 (2–5 h), 3 (5–10 h), 4 (>10 h) per week, treated as numeric |
| Comparator | Lower studytime categories (per one-level increase) |
| Outcome | `G3`: final grade, 0–20 |
| Observation window | One school year (grades G1→G3 same year) |

## 4. Hypotheses (falsifiable)
- **H1 (primary):** β(studytime) > 0 in the adjusted model. Falsified if the two-sided 95% CI of β includes 0 (α = 0.05) or β ≤ 0.
- **H2 (secondary):** Effect is small: |standardised effect| < 0.2 SD per level. Falsified if ≥ 0.2.
- **Smallest effect of interest:** 0.3 grade points per level.

## 5. Exclusion rules (fixed before analysis)
- **E1:** drop rows with missing values in any analysis variable.
- **E2:** drop rows where `studytime` ∉ {1,2,3,4}.
- **E3:** drop rows where `G3` ∉ [0, 20].
- Zero grades (G3 = 0) are **kept** in the primary analysis (see robustness R1).
- Minimum analysable N = 300; otherwise the analysis halts and is reported as not run.

## 6. Transformations
- **T1:** `absences_log = log(1 + absences)`
- **T2:** `age_c = age − mean(age)`
- **T3:** `higher` encoded yes = 1, no = 0

## 7. Statistical tests
Primary model (OLS, HC3 robust standard errors):
`G3 ~ studytime + age_c + failures + absences_log + sex + school + higher`
Report β, 95% CI, p-value, and standardised effect (β / SD(G3)). No other outcomes or exposures are tested, so no multiplicity correction is needed.

## 8. Effect sizes
Unstandardised β (grade points per studytime level) and standardised β/SD(G3). Interpretation thresholds: 0.2 small, 0.5 medium, 0.8 large (Cohen).

## 9. Robustness checks
- **R1:** exclude G3 = 0.
- **R2:** binary exposure (studytime ≥ 3 vs < 3).
- **R3:** bootstrap 95% CI for β (seeded).
Conclusions are called *robust* only if sign and significance agree across the primary model, R1 and R2.

## 10. Deviations policy
Any change after lock is listed in `reports/deviations.md` with date and reason. Exploratory analyses are labelled "exploratory" and kept separate from confirmatory results.

## 11. Reproducibility
Python 3.12.3, pinned in `requirements.lock.txt`; fixed seed 20261130; `make all` reproduces everything. Plan is machine-readable in `config/analysis_plan.json`.

## 12. Synthetic pipeline check (data-blind)
Pipeline tested on synthetic data with a known true effect (+0.8 per level) before real data. Output contracts C1–C6 are in `tests/test_pipeline.py`; results in `reports/synthetic_pipeline_test.txt` (5/5 passed).

| Contract | Expectation |
|---|---|
| C1 | 95% CI covers the true synthetic β |
| C2 | p < 0.05 when the true effect exists |
| C3 | p > 0.01 when outcome is shuffled (null) |
| C4 | E1–E3 remove exactly the 3 planted bad rows |
| C5 | Output has keys `counts`, `primary`, `robustness` with fixed fields |
| C6 | Identical output on repeat runs |
