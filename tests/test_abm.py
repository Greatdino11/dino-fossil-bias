"""Tests for the agent-based cross-check model (src/dinosim/abm.py)."""

import numpy as np

from dinosim import abm
from dinosim.abm import GRID, MONTHS, _draw_year_events, _Taphonomy, run_one_abm
from dinosim.causes import BACKGROUND, CAUSE_CODES, N_CAUSES
from dinosim.sampling import scenario_points
from dinosim.stressors import Stressor
from dinosim.taphonomy import TaphonomyParams

SHORT = {"simulation.years": 80, "simulation.burn_in_years": 20, "species.equilibrium_population": 1500}


def _row(scenario="S1_full", i=0, **overrides):
    row = scenario_points(scenario, n_points=i + 1).iloc[i].to_dict()
    row.update(SHORT)
    row.update(overrides)
    return row


def _tp(**kw):
    base = dict(base_burial_rate=0.0, cause_burial_multiplier=np.ones(N_CAUSES), scavenging_rate=1.0,
                satiation_sigma=0.0, preservation_prob=1.0, discovery_prob=1.0, discovery_gamma=0.0)
    base.update(kw)
    return TaphonomyParams(**base)


def test_outputs_and_reproducibility():
    row = _row()
    a, b = run_one_abm(row, 5), run_one_abm(row, 5)
    for k in ("R", "log_R", "deaths_g", "deaths_s", "expected_specimens_g", "expected_specimens_s"):
        assert k in a
        assert a[k] == b[k] or (np.isnan(a[k]) and np.isnan(b[k]))
    assert a["deaths_g"] > 0 and a["deaths_s"] > 0


def test_event_footprint_hits_the_right_fraction_of_landscape():
    rng = np.random.default_rng(0)
    for footprint in (0.005, 0.05, 0.3):
        s = Stressor(cause=CAUSE_CODES["flood"], rate=1.0, footprint=footprint, lethality=0.5)
        hit = []
        for _ in range(4000):
            months = _draw_year_events([s], rng)
            hit.append(sum(block.mean() for m in months for _, block, _ in m))
        assert abs(np.mean(hit) - footprint) < 0.12 * footprint + 0.001, footprint


def test_destruction_without_burial_follows_the_rate():
    rng = np.random.default_rng(1)
    t = _Taphonomy(_tp(scavenging_rate=2.0), rng)
    t.add(np.full(20000, 1), np.full(20000, BACKGROUND), np.zeros(20000, int))
    for _ in range(MONTHS // 2):
        t.step(np.zeros(GRID * GRID, bool))
    assert abs(t.spots.n.sum() / 20000 - np.exp(-2.0 * 0.5)) < 0.01


def test_satiation_uses_the_current_pile_size():
    """With sigma > 0 a pile that shrinks loses protection, so it fares worse than a fixed-k pile would."""
    rng = np.random.default_rng(2)
    sigma, rate, k, months = 0.5, 3.0, 100, 12
    t = _Taphonomy(_tp(scavenging_rate=rate, satiation_sigma=sigma), rng)
    t.add(np.full(500, k), np.full(500, BACKGROUND), np.zeros(500, int))
    for _ in range(months):
        t.step(np.zeros(GRID * GRID, bool))
    fixed_k = k * np.exp(-rate * k ** -sigma * 1.0)
    assert t.spots.n.mean() < fixed_k


def test_bystander_burial_buries_carcasses_in_a_flood_footprint():
    rng = np.random.default_rng(3)
    mult = np.ones(N_CAUSES)
    mult[CAUSE_CODES["flood"]] = 1e6
    t = _Taphonomy(_tp(base_burial_rate=0.01, cause_burial_multiplier=mult, scavenging_rate=0.0), rng)
    t.add(np.full(10, 3), np.full(10, BACKGROUND), np.arange(10))
    flooded = np.zeros(GRID * GRID, bool)
    flooded[:5] = True
    t.step(flooded)
    buried = np.concatenate(t.buried_sites)
    assert buried.size == 5 and buried.sum() == 15


def test_predation_share_is_calibrated_for_the_solitary_species():
    row = _row(**{"predation.predation_share": 0.3, "predation.predator_specialization": 0.0,
                  "species.background_mortality": 0.15, "stressors.flood.rate": 0.0, "stressors.drought.rate": 0.0,
                  "stressors.ash.rate": 0.0, "stressors.disease.rate": 0.0})
    shares = [run_one_abm(row, s)["predation_share_s"] for s in range(4)]
    assert abs(np.mean(shares) - 0.3) < 0.03


def test_null_and_all_off_give_ratio_near_one():
    null = [run_one_abm(_row("S0_null", i), s)["log_R"] for i in range(3) for s in range(3)]
    off = [run_one_abm(_row("S2e_all_off", i), s)["log_R"] for i in range(3) for s in range(3)]
    assert abs(np.nanmean(null)) < 0.1
    assert abs(np.nanmean(off)) < 0.1


def test_population_stays_near_equilibrium():
    row = _row(**{"species.equilibrium_population": 3000})
    pops = [run_one_abm(row, s)["final_pop_s"] for s in range(3)]
    assert 0.6 * 3000 < np.mean(pops) < 1.4 * 3000


def test_herds_split_and_merge_around_target_size():
    h = abm._Herds.__new__(abm._Herds)
    h.g, h.rng = 20, np.random.default_rng(4)
    h.size = np.array([100, 3, 4, 5, 25, 39], np.int64)
    h._fission_fusion()
    assert h.size.sum() == 176
    assert h.size.max() <= 40 and (h.size[:-1] >= 10).all()
