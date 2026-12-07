"""Model B: predator–prey dynamics.

Per-individual annual predation hazard for a member of a group of size g:

    h(g) = a * P * g**(beta - 1) * v(g),     v(g) = 1 / (1 + kappa * (g - 1))

* g**beta     : how detectable the group is to predators (beta = 0: no more visible than one
                animal; beta = 1: visibility grows in proportion to group size).
* 1 / g       : dilution, since one attack is shared among g members.
* v(g)        : vigilance, since more eyes spot predators sooner.

For g = 1 the hazard is a * P. With beta = 1 and kappa = 0, group living has no effect on
predation risk (the S2d ablation).

Carcass clustering: predator kills are usually single animals at separate places and times
(clusters of 1). With probability `p_multi_kill`, all of one group's predation deaths that
year happen in one attack (an ambush at a water hole, say) and form one cluster.

Calibration. Instead of sweeping the raw attack rate and conversion efficiency, which easily
gives runaway or crashing dynamics, the sweep sets:
  * predation_share   - share of a *solitary* species' deaths caused by predators at equilibrium
  * predator_equilibrium - predator count at equilibrium
  * predator_survival - predators' annual survival
`calibrate` turns these into the attack rate `a` and conversion efficiency so the solitary
species' equilibrium is exactly (equilibrium_population, predator_equilibrium). The gregarious
species then finds its own equilibrium under the same predator traits.

Each species of a paired run has its OWN predator population with identical parameters, so
one prey species' dynamics cannot leak into the other's through a shared predator.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from dinosim.causes import PREDATION


@dataclass(frozen=True)
class PredationParams:
    predation_share: float  # in [0, 1): predation share of solitary deaths at equilibrium
    predator_equilibrium: float  # predator count at equilibrium
    predator_survival: float  # annual predator survival, in (0, 1)
    detectability_beta: float = 1.0
    vigilance_kappa: float = 0.0
    p_multi_kill: float = 0.0
    # Share of predator recruitment that comes from killing THIS prey species (numerical
    # response). 1 = specialist predators that boom and bust with this prey; 0 = generalists
    # sustained by other prey, so their numbers don't depend on this species at all.
    predator_specialization: float = 1.0
    predator_immigration: float = 1.0  # minimum outside recruitment per year (prevents permanent extinction)

    def __post_init__(self) -> None:
        if not 0.0 <= self.predation_share < 1.0:
            raise ValueError("predation_share must be in [0, 1)")
        if not 0.0 < self.predator_survival < 1.0:
            raise ValueError("predator_survival must be in (0, 1)")
        if self.predator_equilibrium <= 0:
            raise ValueError("predator_equilibrium must be positive")
        for name in ("p_multi_kill", "predator_specialization"):
            if not 0.0 <= getattr(self, name) <= 1.0:
                raise ValueError(f"{name} must be in [0, 1]")
        if self.vigilance_kappa < 0 or self.predator_immigration < 0:
            raise ValueError("vigilance_kappa and predator_immigration must be non-negative")


@dataclass(frozen=True)
class CalibratedPredation:
    params: PredationParams
    attack_rate: float  # a
    conversion: float  # new predators per prey killed
    external_recruitment: float  # mean predators recruited per year from other prey / immigration
    equilibrium_hazard: float  # h* = a * P* for a solitary animal


def calibrate(params: PredationParams, background_mortality: float, equilibrium_population: float) -> CalibratedPredation:
    """Solve for attack rate and recruitment so the solitary equilibrium hits the targets.

    `predation_share` is predation's share of non-catastrophe deaths (predation + background)
    for a solitary species at equilibrium.
    """
    psi = params.predation_share
    h_star = background_mortality * psi / (1.0 - psi)
    attack_rate = h_star / params.predator_equilibrium
    kills_at_eq = h_star * equilibrium_population
    recruitment_needed = (1.0 - params.predator_survival) * params.predator_equilibrium
    external = max((1.0 - params.predator_specialization) * recruitment_needed, params.predator_immigration)
    internal = max(recruitment_needed - external, 0.0)
    conversion = internal / kills_at_eq if kills_at_eq > 0 else 0.0
    return CalibratedPredation(params, attack_rate, conversion, external, h_star)


def group_hazard(group_sizes: np.ndarray, predators: float, cal: CalibratedPredation) -> np.ndarray:
    """Per-individual annual predation hazard for members of each group."""
    g = np.asarray(group_sizes, dtype=float)
    p = cal.params
    vigilance = 1.0 / (1.0 + p.vigilance_kappa * (g - 1.0))
    return cal.attack_rate * predators * g ** (p.detectability_beta - 1.0) * vigilance


@dataclass(frozen=True)
class PredationOutcome:
    groups: np.ndarray  # surviving group sizes (empty groups removed)
    cluster_sizes: np.ndarray
    causes: np.ndarray
    kills: int


def apply_predation(
    groups: np.ndarray, predators: float, cal: CalibratedPredation, rng: np.random.Generator
) -> PredationOutcome:
    """One year of predation on a population of groups."""
    groups = np.asarray(groups, dtype=np.int64)
    if groups.size == 0 or predators <= 0 or cal.attack_rate == 0:
        empty = np.array([], dtype=np.int64)
        return PredationOutcome(groups[groups > 0], empty, empty, 0)

    p_kill = -np.expm1(-group_hazard(groups, predators, cal))
    dead = rng.binomial(groups, p_kill)
    survivors = groups - dead

    with_deaths = dead[dead > 0]
    ambush = rng.random(with_deaths.size) < cal.params.p_multi_kill
    clusters = np.concatenate([
        with_deaths[ambush],  # whole group's losses in one attack
        np.ones(int(with_deaths[~ambush].sum()), dtype=np.int64),  # otherwise lone kills
    ])
    return PredationOutcome(
        groups=survivors[survivors > 0],
        cluster_sizes=clusters,
        causes=np.full(clusters.size, PREDATION, dtype=np.int64),
        kills=int(dead.sum()),
    )


def update_predators(predators: int, kills: int, cal: CalibratedPredation, rng: np.random.Generator) -> int:
    """Predators next year: survivors + recruits from this prey's kills + outside recruits."""
    return int(
        rng.binomial(predators, cal.params.predator_survival)
        + rng.poisson(cal.conversion * kills)
        + rng.poisson(cal.external_recruitment)
    )
