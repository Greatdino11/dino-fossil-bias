"""Tests for the paired yearly population loop (Model B dynamics + Model C + background deaths).

Statistical checks average several seeded 200-year runs; tolerances were set from the observed
seed-to-seed spread, with headroom.
"""

import numpy as np
import pytest

from dinosim.causes import BACKGROUND, FLOOD, PREDATION
from dinosim.population import PopulationParams, simulate_pair
from dinosim.predation import PredationParams
from dinosim.stressors import Stressor

POP = PopulationParams(equilibrium_population=5000, background_mortality=0.1)
G = 30
SEEDS = range(8)


def runs(stressors=(), **pred_kw):
    base = dict(predation_share=0.3, predator_equilibrium=100, predator_survival=0.8)
    base.update(pred_kw)
    pred = PredationParams(**base)
    return [simulate_pair(G, POP, pred, list(stressors), np.random.default_rng(s)) for s in SEEDS]


def mean_stat(pairs, idx, fn):
    return float(np.mean([fn(pair[idx]) for pair in pairs]))


mean_n = lambda r: r.population[POP.burn_in_years:].mean()  # noqa: E731
mean_p = lambda r: r.predators[POP.burn_in_years:].mean()  # noqa: E731
pred_share = lambda r: r.deaths_by_cause[PREDATION] / (r.deaths_by_cause[PREDATION] + r.deaths_by_cause[BACKGROUND])  # noqa: E731

GREG, SOL = 0, 1


# --- Calibration: the solitary species lands on its targets ----------------------------------

@pytest.mark.parametrize("w", [0.0, 1.0])
def test_solitary_hits_calibration_targets(w):
    pairs = runs(predator_specialization=w)
    assert mean_stat(pairs, SOL, mean_n) == pytest.approx(5000, rel=0.05)
    assert mean_stat(pairs, SOL, mean_p) == pytest.approx(100, rel=0.10)
    assert mean_stat(pairs, SOL, pred_share) == pytest.approx(0.30, abs=0.03)


# --- Neutrality: if grouping doesn't change risk, the two species match ----------------------

@pytest.mark.parametrize("w", [0.0, 1.0])
def test_neutral_grouping_gives_matching_species(w):
    pairs = runs(predator_specialization=w, detectability_beta=1.0, vigilance_kappa=0.0)
    assert mean_stat(pairs, GREG, mean_n) == pytest.approx(mean_stat(pairs, SOL, mean_n), rel=0.04)
    assert mean_stat(pairs, GREG, pred_share) == pytest.approx(mean_stat(pairs, SOL, pred_share), abs=0.02)


def test_neutral_grouping_with_floods_gives_matching_flood_share():
    floods = [Stressor(FLOOD, rate=0.3, footprint=0.3, lethality=0.3)]
    pairs = runs(stressors=floods, predator_specialization=0.0)
    flood_share = lambda r: r.deaths_by_cause[FLOOD] / r.deaths  # noqa: E731
    assert mean_stat(pairs, GREG, flood_share) == pytest.approx(mean_stat(pairs, SOL, flood_share), abs=0.02)


# --- Protective grouping ---------------------------------------------------------------------

def test_protective_grouping_lowers_predation_and_raises_population():
    pairs = runs(predator_specialization=0.0, detectability_beta=0.3, vigilance_kappa=0.05)
    assert mean_stat(pairs, GREG, pred_share) < 0.5 * mean_stat(pairs, SOL, pred_share)
    assert mean_stat(pairs, GREG, mean_n) > 1.2 * mean_stat(pairs, SOL, mean_n)


def test_specialist_predators_starve_on_protected_herds_but_generalists_dont():
    specialist = runs(predator_specialization=1.0, detectability_beta=0.3, vigilance_kappa=0.05)
    generalist = runs(predator_specialization=0.0, detectability_beta=0.3, vigilance_kappa=0.05)
    assert mean_stat(specialist, GREG, mean_p) < 20
    assert mean_stat(generalist, GREG, mean_p) == pytest.approx(100, rel=0.10)


# --- Bookkeeping -----------------------------------------------------------------------------

def test_records_are_consistent_and_populations_persist():
    floods = [Stressor(FLOOD, rate=0.3, footprint=0.3, lethality=0.3)]
    for greg, sol in runs(stressors=floods, p_multi_kill=0.05):
        for r in (greg, sol):
            assert r.cluster_sizes.sum() == r.deaths
            assert r.cluster_sizes.size == r.causes.size
            assert not r.extinct
        assert np.all(sol.cluster_sizes == 1)


def test_no_predation_share_means_no_predators():
    greg, sol = runs(predation_share=0.0)[0]
    assert greg.deaths_by_cause[PREDATION] == sol.deaths_by_cause[PREDATION] == 0
    assert np.all(sol.predators == 0)


def test_same_seed_is_reproducible():
    pred = PredationParams(0.3, 100, 0.8, 0.5, 0.02, 0.05, 0.5)
    floods = [Stressor(FLOOD, 0.3, 0.3, 0.3)]
    a = simulate_pair(G, POP, pred, floods, np.random.default_rng(7))
    b = simulate_pair(G, POP, pred, floods, np.random.default_rng(7))
    np.testing.assert_array_equal(a[0].population, b[0].population)
    np.testing.assert_array_equal(a[1].cluster_sizes, b[1].cluster_sizes)
