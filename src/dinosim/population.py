"""Yearly population loop for one paired run (gregarious vs solitary species).

Each year, for each species:
  1. Re-form groups from the current population (fission–fusion at annual resolution).
  2. Catastrophes (Model C). The year's events are drawn ONCE and applied to both species.
  3. Predation (Model B), from that species' own predator population.
  4. Background mortality: lone deaths (clusters of 1).
  5. Births: Beverton–Holt, so per-capita births fall as the population grows. Calibrated so a
     solitary species sits at `equilibrium_population` on average.
  6. Predators update from their kills.

Carcass clusters from years after `burn_in_years` are returned for Model A (taphonomy).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field

import numpy as np

from dinosim.causes import BACKGROUND, N_CAUSES
from dinosim.predation import CalibratedPredation, PredationParams, apply_predation, calibrate, update_predators
from dinosim.stressors import Stressor, apply_events, draw_events, make_groups


@dataclass(frozen=True)
class PopulationParams:
    equilibrium_population: int
    background_mortality: float
    years: int = 200
    burn_in_years: int = 50

    def __post_init__(self) -> None:
        if self.equilibrium_population < 1:
            raise ValueError("equilibrium_population must be >= 1")
        if not 0.0 <= self.background_mortality < 1.0:
            raise ValueError("background_mortality must be in [0, 1)")
        if not 0 <= self.burn_in_years < self.years:
            raise ValueError("need 0 <= burn_in_years < years")


@dataclass
class SpeciesRecord:
    group_size: int
    population: np.ndarray  # population at the start of each year
    predators: np.ndarray  # predators at the start of each year
    cluster_sizes: np.ndarray  # recorded death clusters (after burn-in)
    causes: np.ndarray
    deaths_by_cause: np.ndarray = field(default_factory=lambda: np.zeros(N_CAUSES, dtype=np.int64))

    @property
    def deaths(self) -> int:
        return int(self.deaths_by_cause.sum())

    @property
    def extinct(self) -> bool:
        return bool(self.population[-1] == 0)


def expected_stress_mortality(stressors: Sequence[Stressor]) -> float:
    """Expected annual fraction of a population killed by catastrophes (same for any group size)."""
    survive = np.prod([np.exp(-s.rate * s.footprint * s.lethality) for s in stressors]) if stressors else 1.0
    return float(1.0 - survive)


def birth_rate_at_low_density(pop: PopulationParams, cal: CalibratedPredation, stressors: Sequence[Stressor]) -> float:
    """b0 such that births balance expected deaths at the solitary equilibrium.

    Per-capita births are b0 / (1 + N / N*), which equals b0 / 2 at N = N*.
    """
    survive = (1.0 - pop.background_mortality) * np.exp(-cal.equilibrium_hazard) * (1.0 - expected_stress_mortality(stressors))
    return 2.0 * (1.0 - survive)


class _Species:
    def __init__(self, group_size: int, pop: PopulationParams, cal: CalibratedPredation, b0: float):
        self.g = group_size
        self.pop = pop
        self.cal = cal
        self.b0 = b0
        self.n = pop.equilibrium_population
        self.p = int(round(cal.params.predator_equilibrium)) if cal.attack_rate > 0 else 0
        self.pop_history = np.zeros(pop.years, dtype=np.int64)
        self.pred_history = np.zeros(pop.years, dtype=np.int64)
        self.clusters: list[np.ndarray] = []
        self.causes: list[np.ndarray] = []
        self.deaths_by_cause = np.zeros(N_CAUSES, dtype=np.int64)

    def step(self, year: int, events, rng: np.random.Generator) -> None:
        self.pop_history[year] = self.n
        self.pred_history[year] = self.p
        n_start = self.n
        record = year >= self.pop.burn_in_years

        groups = make_groups(self.n, self.g)
        stress = apply_events(groups, events, rng)
        pred = apply_predation(stress.groups, self.p, self.cal, rng)
        alive = int(pred.groups.sum())
        background = int(rng.binomial(alive, self.pop.background_mortality))
        alive -= background

        if record:
            bg_clusters = np.ones(background, dtype=np.int64)
            self.clusters += [stress.cluster_sizes, pred.cluster_sizes, bg_clusters]
            self.causes += [stress.causes, pred.causes, np.full(background, BACKGROUND, dtype=np.int64)]
            np.add.at(self.deaths_by_cause, stress.causes, stress.cluster_sizes)
            np.add.at(self.deaths_by_cause, pred.causes, pred.cluster_sizes)
            self.deaths_by_cause[BACKGROUND] += background

        births = rng.poisson(n_start * self.b0 / (1.0 + n_start / self.pop.equilibrium_population)) if n_start > 0 else 0
        self.n = alive + int(births)
        self.p = update_predators(self.p, pred.kills, self.cal, rng) if self.cal.attack_rate > 0 else 0

    def record(self) -> SpeciesRecord:
        cat = lambda xs: np.concatenate(xs) if xs else np.array([], dtype=np.int64)  # noqa: E731
        return SpeciesRecord(self.g, self.pop_history, self.pred_history, cat(self.clusters), cat(self.causes), self.deaths_by_cause)


def simulate_pair(
    group_size: int,
    pop: PopulationParams,
    predation: PredationParams,
    stressors: Sequence[Stressor],
    rng: np.random.Generator,
) -> tuple[SpeciesRecord, SpeciesRecord]:
    """Simulate a gregarious species (groups of `group_size`) and a solitary twin side by side."""
    if group_size < 1:
        raise ValueError("group_size must be >= 1")
    cal = calibrate(predation, pop.background_mortality, pop.equilibrium_population)
    b0 = birth_rate_at_low_density(pop, cal, stressors)
    greg, sol = _Species(group_size, pop, cal, b0), _Species(1, pop, cal, b0)
    for year in range(pop.years):
        events = draw_events(stressors, rng)  # identical environment for both species
        greg.step(year, events, rng)
        sol.step(year, events, rng)
    return greg.record(), sol.record()
