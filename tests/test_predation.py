"""Unit tests for Model B (predation)."""

import numpy as np
import pytest

from dinosim.causes import N_CAUSES, PREDATION
from dinosim.predation import PredationParams, apply_predation, calibrate, group_hazard, update_predators
from dinosim.stressors import make_groups
from dinosim.taphonomy import TaphonomyParams, fossilize


def cal(**kw):
    base = dict(predation_share=0.3, predator_equilibrium=100, predator_survival=0.8)
    base.update(kw)
    return calibrate(PredationParams(**base), background_mortality=0.1, equilibrium_population=5000)


# --- Calibration ---------------------------------------------------------------------------

def test_calibration_hazard_gives_target_share():
    c = cal()
    assert c.equilibrium_hazard / (c.equilibrium_hazard + 0.1) == pytest.approx(0.3)
    assert c.attack_rate * 100 == pytest.approx(c.equilibrium_hazard)


@pytest.mark.parametrize("w", [0.0, 0.4, 1.0])
def test_calibration_balances_predator_recruitment(w):
    c = cal(predator_specialization=w)
    recruits = c.conversion * c.equilibrium_hazard * 5000 + c.external_recruitment
    assert recruits == pytest.approx((1 - 0.8) * 100)


def test_zero_predation_share_means_no_predation():
    c = cal(predation_share=0.0)
    assert c.attack_rate == 0
    out = apply_predation(make_groups(1000, 10), 100, c, np.random.default_rng(0))
    assert out.kills == 0


# --- Hazard shape ----------------------------------------------------------------------------

def test_solitary_hazard_is_attack_rate_times_predators():
    c = cal(detectability_beta=0.3, vigilance_kappa=0.05)
    assert group_hazard(np.array([1]), 100, c)[0] == pytest.approx(c.attack_rate * 100)


def test_neutral_settings_make_group_size_irrelevant():
    c = cal(detectability_beta=1.0, vigilance_kappa=0.0)
    h = group_hazard(np.array([1, 5, 50, 200]), 100, c)
    np.testing.assert_allclose(h, h[0])


def test_dilution_and_vigilance_protect_groups():
    h_dilution = group_hazard(np.array([1, 30]), 100, cal(detectability_beta=0.5))
    h_vigilance = group_hazard(np.array([1, 30]), 100, cal(detectability_beta=1.0, vigilance_kappa=0.05))
    assert h_dilution[1] < h_dilution[0]
    assert h_vigilance[1] < h_vigilance[0]


# --- Deaths and clustering -------------------------------------------------------------------

def test_expected_kills_match_hazard():
    c = cal()
    groups = make_groups(5000, 20)
    rng = np.random.default_rng(1)
    kills = np.mean([apply_predation(groups, 100, c, rng).kills for _ in range(2000)])
    assert kills == pytest.approx(5000 * -np.expm1(-c.equilibrium_hazard), rel=0.01)


def test_no_ambush_means_single_carcasses():
    out = apply_predation(make_groups(5000, 20), 100, cal(p_multi_kill=0.0), np.random.default_rng(2))
    assert np.all(out.cluster_sizes == 1) and np.all(out.causes == PREDATION)


def test_always_ambush_means_one_cluster_per_group_hit():
    out = apply_predation(make_groups(5000, 20), 1000, cal(p_multi_kill=1.0), np.random.default_rng(3))
    assert out.cluster_sizes.max() > 1
    assert out.cluster_sizes.sum() == out.kills


@pytest.mark.parametrize("group_size", [1, 8, 60])
def test_conservation(group_size):
    groups = make_groups(5000, group_size)
    out = apply_predation(groups, 300, cal(p_multi_kill=0.5), np.random.default_rng(4))
    assert groups.sum() - out.groups.sum() == out.kills == out.cluster_sizes.sum()


def test_predator_update_mean():
    c = cal(predator_specialization=0.5)
    rng = np.random.default_rng(5)
    kills = int(c.equilibrium_hazard * 5000)
    nxt = np.mean([update_predators(100, kills, c, rng) for _ in range(20_000)])
    assert nxt == pytest.approx(100, rel=0.02)


def test_invalid_params_rejected():
    with pytest.raises(ValueError):
        PredationParams(predation_share=1.0, predator_equilibrium=100, predator_survival=0.8)
    with pytest.raises(ValueError):
        PredationParams(predation_share=0.3, predator_equilibrium=100, predator_survival=0.8, predator_specialization=2)


# --- Taphonomy hook: predator kills are partly eaten -----------------------------------------

def test_predation_scavenging_multiplier_lowers_yield():
    def yield_with(mult):
        scav = np.ones(N_CAUSES)
        scav[PREDATION] = mult
        tp = TaphonomyParams(1.0, np.ones(N_CAUSES), 5.0, 0.0, 0.5, 0.5, 0.0, scav)
        sizes = np.ones(200_000, dtype=int)
        return fossilize(sizes, np.full(sizes.size, PREDATION), tp, np.random.default_rng(6)).total_specimens

    assert yield_with(4.0) < 0.5 * yield_with(1.0)
