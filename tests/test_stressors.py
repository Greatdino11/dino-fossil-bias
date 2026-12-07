"""Tests for Model C (environmental stressors)."""

import numpy as np
import pytest

from dinosim.causes import ASH, DROUGHT, FLOOD
from dinosim.stressors import Events, Stressor, apply_events, draw_events, make_groups

N = 2_000
G = 20


def one_event(footprint: float, lethality: float, cause: int = FLOOD) -> Events:
    return Events(np.array([cause]), np.array([footprint]), np.array([lethality]))


def deaths_over_reps(group_size: int, events_fn, reps: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    groups = make_groups(N, group_size)
    return np.array([apply_events(groups, events_fn(rng), rng).deaths for _ in range(reps)])


# --- Groups -------------------------------------------------------------------------------

def test_make_groups():
    np.testing.assert_array_equal(make_groups(10, 3), [3, 3, 3, 1])
    np.testing.assert_array_equal(make_groups(6, 1), np.ones(6))
    assert make_groups(0, 5).size == 0
    with pytest.raises(ValueError):
        make_groups(10, 0)


# --- Fairness: equal expected deaths, different clustering ---------------------------------

def test_expected_deaths_match_analytic_and_each_other():
    expected = N * 0.2 * 0.3
    greg = deaths_over_reps(G, lambda rng: one_event(0.2, 0.3), reps=4000, seed=1)
    sol = deaths_over_reps(1, lambda rng: one_event(0.2, 0.3), reps=4000, seed=2)
    assert greg.mean() == pytest.approx(expected, rel=0.02)
    assert sol.mean() == pytest.approx(expected, rel=0.02)


def test_expected_deaths_equal_with_random_multi_event_years():
    """Several stressors, Poisson counts and Beta lethality: means still match across species."""
    stressors = [
        Stressor(FLOOD, rate=1.0, footprint=0.2, lethality=0.3),
        Stressor(DROUGHT, rate=0.5, footprint=0.4, lethality=0.2),
        Stressor(ASH, rate=0.2, footprint=0.1, lethality=0.8),
    ]
    rng = np.random.default_rng(3)
    greg_groups, sol_groups = make_groups(N, G), make_groups(N, 1)
    greg, sol = [], []
    for _ in range(6000):
        events = draw_events(stressors, rng)  # shared environment, as in a paired run
        greg.append(apply_events(greg_groups, events, rng).deaths)
        sol.append(apply_events(sol_groups, events, rng).deaths)
    assert np.mean(greg) / np.mean(sol) == pytest.approx(1.0, abs=0.03)


def test_gregarious_deaths_are_more_variable():
    greg = deaths_over_reps(G, lambda rng: one_event(0.2, 0.3), reps=2000, seed=4)
    sol = deaths_over_reps(1, lambda rng: one_event(0.2, 0.3), reps=2000, seed=5)
    assert greg.var() > 5 * sol.var()


def test_cluster_shapes():
    rng = np.random.default_rng(6)
    sol = apply_events(make_groups(N, 1), one_event(0.5, 0.5), rng)
    greg = apply_events(make_groups(N, G), one_event(0.5, 0.5), rng)
    assert np.all(sol.cluster_sizes == 1)
    assert greg.cluster_sizes.max() > 1 and greg.cluster_sizes.max() <= G
    assert np.all(greg.causes == FLOOD)


# --- Conservation and limits -----------------------------------------------------------------

@pytest.mark.parametrize("group_size", [1, 7, 50])
def test_conservation(group_size):
    stressors = [Stressor(FLOOD, 3.0, 0.3, 0.4), Stressor(DROUGHT, 2.0, 0.5, 0.3)]
    rng = np.random.default_rng(7)
    groups = make_groups(N, group_size)
    for _ in range(20):
        out = apply_events(groups, draw_events(stressors, rng), rng)
        assert groups.sum() - out.groups.sum() == out.deaths
        assert np.all(out.groups > 0)
        groups = out.groups


def test_zero_rate_means_no_events():
    events = draw_events([Stressor(FLOOD, 0.0, 0.5, 0.5)], np.random.default_rng(0))
    assert len(events) == 0
    out = apply_events(make_groups(N, G), events, np.random.default_rng(0))
    assert out.deaths == 0 and out.groups.sum() == N


def test_total_footprint_and_lethality_kills_everyone():
    out = apply_events(make_groups(N, G), one_event(1.0, 1.0), np.random.default_rng(0))
    assert out.deaths == N and out.groups.size == 0


def test_poisson_event_rate():
    rng = np.random.default_rng(8)
    counts = [len(draw_events([Stressor(FLOOD, 0.4, 0.1, 0.1)], rng)) for _ in range(20_000)]
    assert np.mean(counts) == pytest.approx(0.4, rel=0.03)


def test_lethality_mean():
    rng = np.random.default_rng(9)
    events = draw_events([Stressor(FLOOD, 50_000, 0.1, 0.35)], rng)
    assert events.lethalities.mean() == pytest.approx(0.35, rel=0.01)


def test_same_seed_is_reproducible():
    stressors = [Stressor(FLOOD, 2.0, 0.3, 0.4)]
    a = apply_events(make_groups(N, G), draw_events(stressors, np.random.default_rng(1)), np.random.default_rng(2))
    b = apply_events(make_groups(N, G), draw_events(stressors, np.random.default_rng(1)), np.random.default_rng(2))
    np.testing.assert_array_equal(a.cluster_sizes, b.cluster_sizes)


def test_invalid_stressor_rejected():
    with pytest.raises(ValueError):
        Stressor(FLOOD, rate=-1, footprint=0.1, lethality=0.1)
    with pytest.raises(ValueError):
        Stressor(FLOOD, rate=1, footprint=1.5, lethality=0.1)


def test_from_config():
    s = Stressor.from_config("ash", {"rate": 0.02, "footprint": 0.1, "lethality": 0.9})
    assert s.cause == ASH and s.rate == 0.02
