"""Tests for sampling, the single-run pipeline and the sweep runner."""

import numpy as np
import pytest

from dinosim.pipeline import build_models, run_one
from dinosim.sampling import CONFIG_DIR, apply_overrides, build_space, load_yaml, sample, scenario_points
from dinosim.sweep import run_scenario
from dinosim.taphonomy import TaphonomyParams, fossilize
from dinosim.causes import N_CAUSES

PARAMS = load_yaml(CONFIG_DIR / "params.yaml")
SCENARIOS = load_yaml(CONFIG_DIR / "scenarios.yaml")


# --- Sampling --------------------------------------------------------------------------------

def test_samples_stay_in_range():
    space = build_space(PARAMS)
    df = sample(space, 2000, seed=1)
    for key, spec in space.items():
        if isinstance(spec, dict) and spec["dist"] in ("uniform", "loguniform"):
            assert df[key].between(spec["low"], spec["high"]).all(), key
    assert set(df["taphonomy.habitat"]) == {"floodplain", "upland", "coastal"}


def test_latin_hypercube_covers_each_stratum():
    space = build_space(PARAMS)
    spec = space["predation.detectability_beta"]
    df = sample(space, 100, seed=2)
    u = (df["predation.detectability_beta"] - spec["low"]) / (spec["high"] - spec["low"])
    assert sorted((u * 100).astype(int)) == list(range(100))


def test_every_scenario_override_matches_a_parameter():
    for name in SCENARIOS:
        scenario_points(name, n_points=10)  # raises KeyError on a typo'd override path


def test_scenarios_share_base_points():
    s1 = scenario_points("S1_full", n_points=50)
    s2b = scenario_points("S2b_no_satiation", n_points=50)
    assert (s2b["taphonomy.satiation_sigma"] == 0).all()
    other = [c for c in s1.columns if c != "taphonomy.satiation_sigma"]
    assert s1[other].equals(s2b[other])


def test_null_scenario_is_solitary_and_adversarial_in_range():
    assert (scenario_points("S0_null", n_points=20)["species.group_size"] == 1).all()
    s3 = scenario_points("S3_adversarial", n_points=200)
    assert s3["taphonomy.satiation_sigma"].between(-0.3, 0.0).all()
    assert (s3["taphonomy.habitat"] == "upland").all()


def test_bad_override_rejected():
    with pytest.raises(KeyError):
        apply_overrides(sample(build_space(PARAMS), 5, 0), {"taphonomy.not_a_param": 1}, 0)


# --- Expected-specimens estimator --------------------------------------------------------------

def test_expected_specimens_unbiased():
    tp = TaphonomyParams(1.0, np.ones(N_CAUSES), 5.0, 0.2, 0.5, 0.05, 0.7)
    sizes = np.random.default_rng(0).integers(1, 40, 50_000)
    res = fossilize(sizes, np.zeros_like(sizes), tp, np.random.default_rng(1))
    assert res.total_expected_specimens == pytest.approx(res.total_specimens, rel=0.05)


def test_expected_yield_analytic_cases():
    from dinosim.taphonomy import expected_yield_given_buried as ey
    # One buried carcass: preserved with p, then found with d.
    assert ey(np.array([1]), 0.1, 0.05, 0.7)[0] == pytest.approx(0.1 * 0.05)
    # gamma = 0: site found with d regardless of size -> b * p * d.
    assert ey(np.array([20]), 0.3, 0.05, 0.0)[0] == pytest.approx(20 * 0.3 * 0.05)
    assert ey(np.array([0]), 0.3, 0.05, 1.0)[0] == 0.0


def test_expected_yield_matches_simulation_for_rare_preservation():
    tp = TaphonomyParams(1.0, np.ones(N_CAUSES), 0.0, 0.0, 0.02, 0.3, 1.0)  # no scavenging: all buried
    sizes = np.full(200_000, 15)
    res = fossilize(sizes, np.zeros_like(sizes), tp, np.random.default_rng(3))
    assert res.total_expected_specimens == pytest.approx(res.total_specimens, rel=0.03)


# --- Pipeline ----------------------------------------------------------------------------------

def _row(scenario="S1_full", i=0, **overrides):
    row = scenario_points(scenario, n_points=i + 1).iloc[i].to_dict()
    row.update(overrides)
    return row


def test_build_models_picks_habitat_values():
    row = _row(**{"taphonomy.habitat": "upland"})
    m = build_models(row)
    assert m["taphonomy"].base_burial_rate == row["taphonomy.base_burial_rate.upland"]
    assert m["taphonomy"].preservation_prob == row["taphonomy.preservation_prob.upland"]
    assert len(m["stressors"]) == 4


def test_run_one_outputs_and_reproducibility():
    row = _row(**{"simulation.years": 80, "simulation.burn_in_years": 20})
    a, b = run_one(row, 123), run_one(row, 123)
    assert a == b or all((a[k] == b[k]) or (np.isnan(a[k]) and np.isnan(b[k])) for k in a)
    for key in ("R", "log_R", "deaths_g", "deaths_s", "expected_specimens_g", "mean_pop_g"):
        assert key in a
    assert a["deaths_g"] > 0 and a["deaths_s"] > 0


def test_null_row_gives_ratio_near_one_on_average():
    rows = [_row("S0_null", i, **{"simulation.years": 100, "simulation.burn_in_years": 20}) for i in range(4)]
    log_r = [run_one(r, s)["log_R"] for r in rows for s in range(3)]
    assert abs(np.nanmean(log_r)) < 0.1


# --- Sweep runner --------------------------------------------------------------------------------

def test_run_scenario_writes_parquet(tmp_path):
    df = run_scenario("S0_null", n_points=4, replicates=2, jobs=1, out_dir=tmp_path, batch_points=3)
    assert sorted(p.name for p in (tmp_path / "S0_null").glob("*.parquet")) == ["part-00000.parquet", "part-00001.parquet"]
    assert len(df) == 8 and df["error"].isna().all()
    assert set(df["replicate"]) == {0, 1}


def test_run_scenario_resumes_without_rerunning(tmp_path):
    run_scenario("S0_null", n_points=4, replicates=1, jobs=1, out_dir=tmp_path, batch_points=2)
    first = tmp_path / "S0_null" / "part-00000.parquet"
    mtime = first.stat().st_mtime_ns
    df = run_scenario("S0_null", n_points=4, replicates=1, jobs=1, out_dir=tmp_path, batch_points=2)
    assert first.stat().st_mtime_ns == mtime and len(df) == 4
