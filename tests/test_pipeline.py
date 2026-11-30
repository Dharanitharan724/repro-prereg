"""Data-blind pipeline check on synthetic fixtures + output contract."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
import pipeline, make_synthetic as ms

KEYS_PRIMARY = {"beta", "ci95", "p", "std_effect", "n"}

def test_recovers_known_effect(tmp_path):
    f = tmp_path / "s.csv"; ms.make(seed=1).to_csv(f, index=False)
    r = pipeline.run(f)
    lo, hi = r["primary"]["ci95"]
    assert lo < ms.TRUE_BETA < hi            # contract C1: CI covers truth
    assert r["primary"]["p"] < 0.05          # contract C2: detects real effect

def test_null_effect_not_detected(tmp_path):
    d = ms.make(seed=2); d["G3"] = d["G3"].sample(frac=1, random_state=0).values  # break link
    f = tmp_path / "n.csv"; d.to_csv(f, index=False)
    assert pipeline.run(f)["primary"]["p"] > 0.01   # contract C3

def test_exclusions_applied(tmp_path):
    f = tmp_path / "d.csv"; ms.make(seed=3, with_dirt=True).to_csv(f, index=False)
    r = pipeline.run(f)
    assert r["counts"]["n_raw"] - r["counts"]["n_analysed"] == 3   # contract C4: E1,E2,E3

def test_output_contract(tmp_path):
    f = tmp_path / "s.csv"; ms.make(seed=4).to_csv(f, index=False)
    r = pipeline.run(f)
    assert set(r) == {"counts", "primary", "robustness"}            # contract C5
    assert set(r["primary"]) == KEYS_PRIMARY
    assert {"R1_no_zero_G3", "R2_binary_exposure", "R3_bootstrap_ci95"} <= set(r["robustness"])

def test_deterministic(tmp_path):
    f = tmp_path / "s.csv"; ms.make(seed=5).to_csv(f, index=False)
    assert pipeline.run(f) == pipeline.run(f)                       # contract C6
