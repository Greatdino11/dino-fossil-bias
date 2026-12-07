"""Tests for Model A (taphonomy) and the representation-ratio metric.

Statistical tests use fixed seeds, high preservation/discovery probabilities (so counts are
large) and tolerances well above the sampling error, so they are deterministic and not flaky.
"""

import numpy as np
import pytest

from dinosim.metrics import log_representation_ratio, representation_ratio
from dinosim.taphonomy import ASH, BACKGROUND, FLOOD, N_CAUSES, TaphonomyParams, fossilize

N_CARCASSES = 400_000


def make_params(**overrides) -> TaphonomyParams:
    base = dict(
        base_burial_rate=1.0,
        cause_burial_multiplier=np.ones(N_CAUSES),
        scavenging_rate=5.0,
        satiation_sigma=0.0,
        preservation_prob=0.5,
        discovery_prob=0.5,
        discovery_gamma=0.0,
    )
    base.update(overrides)
    return TaphonomyParams(**base)


MIN_CLUSTERS = 40_000  # whole-cluster outcomes are correlated, so big clusters need many draws


def per_carcass_yield(cluster_size: int, params: TaphonomyParams, seed: int, cause: int = BACKGROUND) -> float:
    n_clusters = max(N_CARCASSES // cluster_size, MIN_CLUSTERS)
    sizes = np.full(n_clusters, cluster_size)
    causes = np.full(n_clusters, cause)
    result = fossilize(sizes, causes, params, np.random.default_rng(seed))
    return result.total_specimens / sizes.sum()


# --- Null and neutrality: the model must not create bias by itself -------------------

def test_null_singles_vs_singles_gives_ratio_one():
    p = make_params()
    a = per_carcass_yield(1, p, seed=1)
    b = per_carcass_yield(1, p, seed=2)
    assert a / b == pytest.approx(1.0, abs=0.02)


def test_matches_analytic_expectation():
    # E[exp(-s*T)] with T ~ Exp(b) is b / (b + s); then x preservation x discovery.
    p = make_params()
    expected = 1.0 / (1.0 + 5.0) * 0.5 * 0.5
    assert per_carcass_yield(1, p, seed=3) == pytest.approx(expected, rel=0.02)


@pytest.mark.parametrize("cluster_size", [5, 20, 100])
def test_clustering_alone_is_neutral_when_mechanisms_off(cluster_size):
    """sigma = 0, gamma = 0, same burial: clusters and singles have equal expected yield."""
    p = make_params()
    expected = 1.0 / (1.0 + 5.0) * 0.5 * 0.5
    assert per_carcass_yield(cluster_size, p, seed=5) == pytest.approx(expected, rel=0.04)


# --- Each mechanism moves the result in the direction it should ----------------------

def test_discovery_gamma_favors_clusters():
    p = make_params(discovery_prob=0.05, discovery_gamma=1.0)
    assert per_carcass_yield(20, p, seed=6) > 1.5 * per_carcass_yield(1, p, seed=7)


def test_positive_satiation_favors_clusters():
    p = make_params(satiation_sigma=0.5)
    assert per_carcass_yield(20, p, seed=8) > 1.3 * per_carcass_yield(1, p, seed=9)


def test_negative_satiation_penalizes_clusters():
    p = make_params(satiation_sigma=-0.3)
    assert per_carcass_yield(20, p, seed=10) < 0.8 * per_carcass_yield(1, p, seed=11)


@pytest.mark.parametrize("cause", [FLOOD, ASH])
def test_rapid_burial_causes_raise_yield(cause):
    mult = np.ones(N_CAUSES)
    mult[cause] = 200.0
    p = make_params(cause_burial_multiplier=mult)
    assert per_carcass_yield(1, p, seed=12, cause=cause) > 2 * per_carcass_yield(1, p, seed=13)


# --- Deterministic limits --------------------------------------------------------------

def test_no_scavenging_means_everything_is_buried():
    p = make_params(scavenging_rate=0.0)
    sizes = np.array([1, 3, 50, 7])
    result = fossilize(sizes, np.zeros(4, int), p, np.random.default_rng(0))
    np.testing.assert_array_equal(result.buried, sizes)


def test_no_burial_means_no_fossils():
    p = make_params(base_burial_rate=0.0)
    sizes = np.full(10_000, 10)
    result = fossilize(sizes, np.zeros_like(sizes), p, np.random.default_rng(0))
    assert result.total_specimens == 0 and not result.detected


def test_no_preservation_means_no_fossils():
    p = make_params(preservation_prob=0.0)
    sizes = np.full(10_000, 10)
    result = fossilize(sizes, np.zeros_like(sizes), p, np.random.default_rng(0))
    assert result.total_specimens == 0


def test_yield_increases_with_preservation():
    yields = [per_carcass_yield(5, make_params(preservation_prob=pp), seed=20) for pp in (0.1, 0.3, 0.6, 0.9)]
    assert yields == sorted(yields)


def test_same_seed_is_reproducible():
    p = make_params(satiation_sigma=0.2, discovery_gamma=0.5)
    sizes = np.random.default_rng(99).integers(1, 50, 1000)
    causes = np.random.default_rng(98).integers(0, N_CAUSES, 1000)
    a = fossilize(sizes, causes, p, np.random.default_rng(42))
    b = fossilize(sizes, causes, p, np.random.default_rng(42))
    np.testing.assert_array_equal(a.specimens, b.specimens)


def test_invalid_inputs_rejected():
    with pytest.raises(ValueError):
        make_params(preservation_prob=1.5)
    with pytest.raises(ValueError):
        fossilize(np.array([0]), np.array([0]), make_params(), np.random.default_rng(0))


# --- Metric ----------------------------------------------------------------------------

def test_representation_ratio_basic():
    assert representation_ratio(10, 100, 10, 100) == pytest.approx(1.0)
    assert representation_ratio(20, 100, 10, 100) == pytest.approx(2.0)
    assert log_representation_ratio(10, 100, 20, 100) == pytest.approx(np.log(0.5))


def test_representation_ratio_undefined_when_no_fossils():
    assert np.isnan(representation_ratio(0, 100, 10, 100))
    assert np.isnan(representation_ratio(10, 100, 0, 100))


# --- Shared site fate (preservation correlation) -----------------------------------------------

from dinosim.taphonomy import expected_given_buried, preserve  # noqa: E402


def test_rho_zero_matches_independent_binomial():
    from scipy.stats import binom
    b, p, d, g = 7, 0.2, 0.05, 0.6
    n = np.arange(1, b + 1)
    manual = np.sum(binom.pmf(n, b, p) * n * (1 - (1 - d) ** (n ** g)))
    spec, _ = expected_given_buried(np.array([b]), p, d, g, 0.0)
    assert np.isclose(spec[0], manual)


@pytest.mark.parametrize("rho", [0.3, 0.8])
def test_correlated_expectation_matches_simulation(rho):
    rng = np.random.default_rng(11)
    b, p, d, g = 12, 0.15, 0.3, 0.8
    buried = np.full(200_000, b)
    n = preserve(buried, p, rho, rng)
    found = rng.random(n.size) < np.where(n > 0, 1 - (1 - d) ** (n.astype(float) ** g), 0.0)
    spec, site = expected_given_buried(np.array([b]), p, d, g, rho)
    assert np.isclose(np.mean(np.where(found, n, 0)), spec[0], rtol=0.03)
    assert np.isclose(found.mean(), site[0], rtol=0.03)


def test_all_or_nothing_preservation():
    n = preserve(np.full(10_000, 5), 0.3, 1.0, np.random.default_rng(12))
    assert set(np.unique(n)) <= {0, 5}
    assert abs((n == 5).mean() - 0.3) < 0.02


def test_shared_fate_keeps_mean_preserved_count():
    rng = np.random.default_rng(13)
    for rho in (0.0, 0.5, 1.0):
        assert abs(preserve(np.full(100_000, 20), 0.1, rho, rng).mean() - 2.0) < 0.05


def test_without_discovery_bonus_correlation_leaves_expected_specimens_unchanged():
    b = np.array([1, 4, 30])
    base, _ = expected_given_buried(b, 0.05, 0.02, 0.0, 0.0)
    for rho in (0.3, 0.9, 1.0):
        spec, _ = expected_given_buried(b, 0.05, 0.02, 0.0, rho)
        assert np.allclose(spec, base)


def test_shared_fate_means_fewer_sites():
    b = np.array([30])
    sites = [expected_given_buried(b, 0.05, 0.02, 0.5, rho)[1][0] for rho in (0.0, 0.5, 1.0)]
    assert sites[0] > sites[1] > sites[2]
