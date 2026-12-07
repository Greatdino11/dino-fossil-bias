"""Combined Model C -> Model A checks: stressor deaths run through the fossilization pipeline.

These test the claim's core logic in miniature: does dying in clusters, on its own, make a
species more likely to be found as fossils?
"""

import numpy as np
import pytest

from dinosim.causes import FLOOD, N_CAUSES
from dinosim.metrics import representation_ratio
from dinosim.stressors import Stressor, apply_events, draw_events, make_groups
from dinosim.taphonomy import TaphonomyParams, fossilize

N = 5_000
G = 25
YEARS = 400
FLOODS = [Stressor(FLOOD, rate=1.0, footprint=0.3, lethality=0.3)]


def taphonomy(sigma: float, gamma: float, flood_multiplier: float = 1.0, discovery: float = 0.5) -> TaphonomyParams:
    mult = np.ones(N_CAUSES)
    mult[FLOOD] = flood_multiplier
    return TaphonomyParams(
        base_burial_rate=1.0,
        cause_burial_multiplier=mult,
        scavenging_rate=5.0,
        satiation_sigma=sigma,
        preservation_prob=0.5,
        discovery_prob=discovery,
        discovery_gamma=gamma,
    )


def paired_ratio(tp: TaphonomyParams, seed: int) -> float:
    """Pooled R over many independent years of floods hitting both species."""
    rng = np.random.default_rng(seed)
    greg_groups, sol_groups = make_groups(N, G), make_groups(N, 1)
    totals = np.zeros(4)  # fossils_g, deaths_g, fossils_s, deaths_s
    for _ in range(YEARS):
        events = draw_events(FLOODS, rng)
        for offset, groups in ((0, greg_groups), (2, sol_groups)):
            out = apply_events(groups, events, rng)
            fossils = fossilize(out.cluster_sizes, out.causes, tp, rng).total_specimens
            totals[offset] += fossils
            totals[offset + 1] += out.deaths
    return float(representation_ratio(*totals))


@pytest.mark.parametrize("flood_multiplier", [1.0, 200.0])
def test_mass_mortality_alone_creates_no_bias(flood_multiplier):
    """With no scavenger satiation and no bonebed discovery bonus, R ~ 1 even when floods bury
    their victims almost instantly: solitary flood victims get the same fast burial."""
    assert paired_ratio(taphonomy(sigma=0.0, gamma=0.0, flood_multiplier=flood_multiplier), seed=1) == pytest.approx(1.0, abs=0.06)


def test_discovery_bonus_creates_overrepresentation():
    assert paired_ratio(taphonomy(sigma=0.0, gamma=1.0, discovery=0.05), seed=2) > 1.5


def test_scavenger_satiation_creates_overrepresentation():
    assert paired_ratio(taphonomy(sigma=0.5, gamma=0.0), seed=3) > 1.3


def test_scavenger_attraction_creates_underrepresentation():
    assert paired_ratio(taphonomy(sigma=-0.3, gamma=0.0), seed=4) < 0.85
