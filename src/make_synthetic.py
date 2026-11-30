"""Synthetic fixture generator: same schema as student-mat.csv, KNOWN true effect (+0.8 per studytime level)."""
import numpy as np, pandas as pd

TRUE_BETA = 0.8

def make(n=395, seed=1, with_dirt=False):
    r = np.random.default_rng(seed)
    df = pd.DataFrame({
        "school": r.choice(["GP", "MS"], n, p=[.88, .12]),
        "sex": r.choice(["F", "M"], n),
        "age": r.integers(15, 23, n),
        "studytime": r.integers(1, 5, n),
        "failures": r.choice([0, 1, 2, 3], n, p=[.8, .1, .05, .05]),
        "absences": r.poisson(5, n),
        "higher": r.choice(["yes", "no"], n, p=[.95, .05]),
    })
    df["G3"] = np.clip(np.round(8 + TRUE_BETA * df.studytime - 1.5 * df.failures
                                + r.normal(0, 2.5, n)), 0, 20).astype(int)
    if with_dirt:
        df.loc[0, "studytime"] = 9; df.loc[1, "G3"] = 35; df.loc[2, "absences"] = np.nan
    return df
