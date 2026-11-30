"""Preregistered analysis pipeline. Written and tested BEFORE touching real outcomes."""
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

PLAN = json.loads((Path(__file__).parent.parent / "config" / "analysis_plan.json").read_text())
REQUIRED = [PLAN["outcome"], PLAN["exposure"]] + PLAN["covariates"]


def load(path):
    sep = ";" if open(path).readline().count(";") > 3 else ","
    return pd.read_csv(path, sep=sep)


def clean(df):
    """Exclusion rules E1-E3 (see PREREGISTRATION.md)."""
    n0 = len(df)
    df = df.dropna(subset=REQUIRED)                      # E1: missing required vars
    df = df[df["studytime"].between(1, 4)]               # E2: invalid exposure code
    df = df[df["G3"].between(0, 20)]                     # E3: out-of-range grade
    return df.reset_index(drop=True), {"n_raw": n0, "n_analysed": len(df)}


def transform(df):
    df = df.copy()
    df["higher"] = df["higher"].map({"yes": 1, "no": 0}).fillna(df["higher"])
    df["absences_log"] = np.log1p(df["absences"])        # T1: log1p absences
    df["age_c"] = df["age"] - df["age"].mean()           # T2: centre age
    return df


FORMULA = "G3 ~ studytime + age_c + failures + absences_log + C(sex) + C(school) + higher"


def primary(df):
    """H1: OLS slope of studytime on G3, HC3 robust SE, two-sided alpha=.05."""
    m = smf.ols(FORMULA, df).fit(cov_type="HC3")
    b, ci = m.params["studytime"], m.conf_int().loc["studytime"].tolist()
    sd = df["G3"].std(ddof=1)
    return {"beta": b, "ci95": ci, "p": m.pvalues["studytime"], "std_effect": b / sd, "n": int(m.nobs)}


def robustness(df):
    out = {}
    d = df[df["G3"] > 0]                                  # R1: drop zero grades
    out["R1_no_zero_G3"] = primary(d)
    d = df.copy(); d["studytime_hi"] = (d["studytime"] >= 3).astype(int)   # R2: binary exposure
    m = smf.ols(FORMULA.replace("studytime +", "studytime_hi +"), d).fit(cov_type="HC3")
    out["R2_binary_exposure"] = {"beta": m.params["studytime_hi"], "p": m.pvalues["studytime_hi"]}
    rng = np.random.default_rng(PLAN["seed"])             # R3: bootstrap CI
    bs = [primary(df.sample(len(df), replace=True, random_state=int(rng.integers(1e9))))["beta"]
          for _ in range(PLAN["bootstrap_reps"] // 20)]
    out["R3_bootstrap_ci95"] = list(np.percentile(bs, [2.5, 97.5]))
    return out


def run(path):
    raw = load(path)
    df, counts = clean(raw)
    if counts["n_analysed"] < PLAN["min_rows_after_exclusion"]:
        raise ValueError("Below preregistered minimum sample size")
    df = transform(df)
    return {"counts": counts, "primary": primary(df), "robustness": robustness(df)}


if __name__ == "__main__":
    res = run(sys.argv[1])
    Path("data/processed").mkdir(parents=True, exist_ok=True)
    Path("data/processed/results.json").write_text(json.dumps(res, indent=2, default=float))
    print(json.dumps(res, indent=2, default=float))
