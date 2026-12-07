"""Model C: environmental stressors (floods, droughts, ashfall, disease).

A population is an array of group sizes: gregarious species are many groups of size g,
solitary species are groups of size 1. Each year:

1. `draw_events` draws the catastrophes for that year. Each stressor type occurs as a Poisson
   process (`rate` per year). Each event hits a fraction `footprint` of the species' range and
   kills with a lethality m ~ Beta(mean = `lethality`, concentration = `lethality_concentration`).
   Events are drawn ONCE per year and applied to both species of a paired run, so both face
   the identical environment.

2. `apply_events` applies them to a population. Each group is inside an event's footprint
   independently with probability `footprint`. Inside, each member dies with probability m.
   The dead of one group form one carcass cluster at one site.

The key asymmetry, and the fairness guarantee:
  * Every individual's chance of dying in an event is footprint x m, whatever its group size,
    so EXPECTED deaths are identical for gregarious and solitary species.
  * Only the clustering (and so the variance) differs: a gregarious group is hit or missed as
    a unit and leaves a cluster of carcasses; solitary animals leave single carcasses.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from dinosim.causes import CAUSE_CODES, N_CAUSES


@dataclass(frozen=True)
class Stressor:
    cause: int
    rate: float  # events per year
    footprint: float  # fraction of the range each event hits, in [0, 1]
    lethality: float  # mean kill probability inside the footprint, in [0, 1]
    lethality_concentration: float = 10.0  # Beta concentration; higher = less event-to-event spread

    def __post_init__(self) -> None:
        if not 0 <= self.cause < N_CAUSES:
            raise ValueError(f"unknown cause code {self.cause}")
        if self.rate < 0:
            raise ValueError("rate must be non-negative")
        for name in ("footprint", "lethality"):
            if not 0.0 <= getattr(self, name) <= 1.0:
                raise ValueError(f"{name} must be in [0, 1]")
        if self.lethality_concentration <= 0:
            raise ValueError("lethality_concentration must be positive")

    @classmethod
    def from_config(cls, name: str, cfg: dict) -> Stressor:
        return cls(
            cause=CAUSE_CODES[name],
            rate=cfg["rate"],
            footprint=cfg["footprint"],
            lethality=cfg["lethality"],
            lethality_concentration=cfg.get("lethality_concentration", 10.0),
        )


@dataclass(frozen=True)
class Events:
    """The catastrophes of one year, in the order they happen."""

    causes: np.ndarray
    footprints: np.ndarray
    lethalities: np.ndarray

    def __len__(self) -> int:
        return len(self.causes)


@dataclass(frozen=True)
class StressorOutcome:
    groups: np.ndarray  # surviving group sizes (empty groups removed)
    cluster_sizes: np.ndarray  # carcasses per death cluster
    causes: np.ndarray  # cause code per death cluster

    @property
    def deaths(self) -> int:
        return int(self.cluster_sizes.sum())


def make_groups(population: int, group_size: int) -> np.ndarray:
    """Split a population into groups of `group_size`; the remainder forms one smaller group."""
    if population < 0 or group_size < 1:
        raise ValueError("population must be >= 0 and group_size >= 1")
    n_full, remainder = divmod(population, group_size)
    groups = np.full(n_full, group_size, dtype=np.int64)
    return np.append(groups, remainder) if remainder else groups


def _sample_lethality(mean: float, concentration: float, size: int, rng: np.random.Generator) -> np.ndarray:
    if mean in (0.0, 1.0):
        return np.full(size, mean)
    return rng.beta(mean * concentration, (1.0 - mean) * concentration, size)


def draw_events(stressors: Sequence[Stressor], rng: np.random.Generator) -> Events:
    """Draw one year's catastrophes for all stressor types, in random order."""
    causes, footprints, lethalities = [], [], []
    for s in stressors:
        n = rng.poisson(s.rate)
        if n == 0:
            continue
        causes.append(np.full(n, s.cause, dtype=np.int64))
        footprints.append(np.full(n, s.footprint))
        lethalities.append(_sample_lethality(s.lethality, s.lethality_concentration, n, rng))
    if not causes:
        empty = np.array([], dtype=float)
        return Events(np.array([], dtype=np.int64), empty, empty)
    order = rng.permutation(sum(len(c) for c in causes))
    return Events(
        np.concatenate(causes)[order],
        np.concatenate(footprints)[order],
        np.concatenate(lethalities)[order],
    )


def apply_events(groups: np.ndarray, events: Events, rng: np.random.Generator) -> StressorOutcome:
    """Apply a year's events to a population of groups, returning survivors and carcass clusters."""
    groups = np.asarray(groups, dtype=np.int64).copy()
    cluster_sizes: list[np.ndarray] = []
    cluster_causes: list[np.ndarray] = []

    for cause, footprint, lethality in zip(events.causes, events.footprints, events.lethalities):
        hit = np.flatnonzero(rng.random(groups.size) < footprint)
        if hit.size == 0:
            continue
        dead = rng.binomial(groups[hit], lethality)
        groups[hit] -= dead
        dead = dead[dead > 0]
        cluster_sizes.append(dead)
        cluster_causes.append(np.full(dead.size, cause, dtype=np.int64))

    return StressorOutcome(
        groups=groups[groups > 0],
        cluster_sizes=np.concatenate(cluster_sizes) if cluster_sizes else np.array([], dtype=np.int64),
        causes=np.concatenate(cluster_causes) if cluster_causes else np.array([], dtype=np.int64),
    )
