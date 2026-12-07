"""Model A: taphonomy — how death events become (or fail to become) found fossils.

Each death event is a *cluster* of k carcasses that died together at one place and time
(k = 1 for a lone death). Every cluster goes through four stages:

1. Burial.       One burial time per cluster, T_b ~ Exp(base_burial_rate * cause_multiplier).
                 A cluster lies at one spot, so its carcasses share one burial event.
2. Destruction.  Each carcass is destroyed independently at rate
                 scavenging_rate * cause_scavenging_multiplier * k**(-satiation_sigma). A carcass survives to burial with
                 probability exp(-rate * T_b), so survivors ~ Binomial(k, that probability).
                 sigma > 0: scavengers are satiated by big clusters (each carcass safer).
                 sigma < 0: big clusters attract scavengers (each carcass less safe).
3. Preservation. Each buried carcass is preserved independently with preservation_prob.
4. Discovery.    A site holding n preserved carcasses is found with probability
                 1 - (1 - discovery_prob) ** (n ** discovery_gamma); if found, all n are
                 collected. gamma = 0 means a site is found with discovery_prob regardless of
                 size, which gives clustered and lone carcasses the same expected yield.

Neutrality property (tested): with satiation_sigma = 0, discovery_gamma = 0 and equal burial
rates, clustering carcasses changes the variance of the fossil count but not its mean.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.stats import binom

from dinosim.causes import ASH, BACKGROUND, CAUSE_NAMES, DISEASE, DROUGHT, FLOOD, N_CAUSES, PREDATION  # noqa: F401


@dataclass(frozen=True)
class TaphonomyParams:
    base_burial_rate: float
    cause_burial_multiplier: np.ndarray  # shape (N_CAUSES,)
    scavenging_rate: float
    satiation_sigma: float
    preservation_prob: float
    discovery_prob: float
    discovery_gamma: float
    # Multiplier on destruction rate by cause. Defaults to all ones; predator kills are
    # partly eaten already, so the predation entry is typically > 1.
    cause_scavenging_multiplier: np.ndarray | None = None

    def __post_init__(self) -> None:
        burial = np.asarray(self.cause_burial_multiplier, dtype=float)
        scav = np.ones(N_CAUSES) if self.cause_scavenging_multiplier is None else np.asarray(self.cause_scavenging_multiplier, dtype=float)
        for name, mult in (("cause_burial_multiplier", burial), ("cause_scavenging_multiplier", scav)):
            if mult.shape != (N_CAUSES,):
                raise ValueError(f"{name} must have shape ({N_CAUSES},)")
            if np.any(mult < 0):
                raise ValueError(f"{name} must be non-negative")
        if self.base_burial_rate < 0 or self.scavenging_rate < 0:
            raise ValueError("rates must be non-negative")
        for name in ("preservation_prob", "discovery_prob"):
            if not 0.0 <= getattr(self, name) <= 1.0:
                raise ValueError(f"{name} must be in [0, 1]")
        object.__setattr__(self, "cause_burial_multiplier", burial)
        object.__setattr__(self, "cause_scavenging_multiplier", scav)


@dataclass(frozen=True)
class TaphonomyResult:
    specimens: np.ndarray  # collected specimens per cluster
    site_found: np.ndarray  # bool per cluster
    buried: np.ndarray  # carcasses buried per cluster (diagnostic)
    # Expected specimens per cluster given what was BURIED: averages exactly over the
    # preservation and discovery draws (Rao–Blackwellized). Same mean as `specimens`, far less
    # noise, and R stays defined even when preservation and discovery are rare.
    expected_specimens: np.ndarray | None = None

    @property
    def total_expected_specimens(self) -> float:
        return float(self.expected_specimens.sum())

    @property
    def total_specimens(self) -> int:
        return int(self.specimens.sum())

    @property
    def total_sites(self) -> int:
        return int(self.site_found.sum())

    @property
    def detected(self) -> bool:
        return self.total_specimens > 0


def fossilize(
    cluster_sizes: np.ndarray,
    causes: np.ndarray,
    params: TaphonomyParams,
    rng: np.random.Generator,
) -> TaphonomyResult:
    """Run every death cluster through burial, destruction, preservation and discovery."""
    k = np.asarray(cluster_sizes, dtype=np.int64)
    causes = np.asarray(causes, dtype=np.int64)
    if k.shape != causes.shape:
        raise ValueError("cluster_sizes and causes must have the same shape")
    if np.any(k < 1):
        raise ValueError("cluster sizes must be >= 1")

    # 1. Burial time per cluster (inf when the burial rate is zero).
    burial_rate = params.base_burial_rate * params.cause_burial_multiplier[causes]
    with np.errstate(divide="ignore"):
        t_burial = np.where(burial_rate > 0, rng.exponential(1.0, k.shape) / burial_rate, np.inf)

    # 2. Each carcass survives destruction until burial.
    destroy_rate = (
        params.scavenging_rate
        * params.cause_scavenging_multiplier[causes]
        * k.astype(float) ** (-params.satiation_sigma)
    )
    with np.errstate(invalid="ignore"):
        exposure = destroy_rate * t_burial
    p_survive = np.where(np.isinf(t_burial), 0.0, np.exp(-np.nan_to_num(exposure, nan=0.0)))
    buried = rng.binomial(k, p_survive)

    # 3. Preservation of each buried carcass.
    preserved = rng.binomial(buried, params.preservation_prob)

    # 4. Discovery of the site, then collection of everything preserved there.
    has_bones = preserved > 0
    effective_n = np.where(has_bones, preserved.astype(float) ** params.discovery_gamma, 0.0)
    p_find = np.where(has_bones, 1.0 - (1.0 - params.discovery_prob) ** effective_n, 0.0)
    site_found = rng.random(k.shape) < p_find
    specimens = np.where(site_found, preserved, 0)

    expected = expected_yield_given_buried(buried, params.preservation_prob, params.discovery_prob, params.discovery_gamma)
    return TaphonomyResult(specimens=specimens, site_found=site_found, buried=buried, expected_specimens=expected)


def expected_yield_given_buried(buried: np.ndarray, p_pres: float, d: float, gamma: float) -> np.ndarray:
    """E[specimens | b buried] = sum_n Binom(n; b, p_pres) * n * (1 - (1 - d) ** (n ** gamma)).

    Computed once per distinct b (cluster sizes repeat a lot), then mapped back.
    """
    buried = np.asarray(buried, dtype=np.int64)
    unique_b, inverse = np.unique(buried, return_inverse=True)
    values = np.zeros(unique_b.size)
    for i, b in enumerate(unique_b):
        if b == 0:
            continue
        n = np.arange(1, b + 1)
        values[i] = np.sum(binom.pmf(n, b, p_pres) * n * (1.0 - (1.0 - d) ** (n.astype(float) ** gamma)))
    return values[inverse].reshape(buried.shape)
