"""Agent-based cross-check (PLAN Phase 6): an independent implementation of the same question.

It reads the same parameter rows as the cohort model and returns the same outcome (R), but
it replaces the cohort model's main abstractions with explicit agents and processes. Where the
cohort model and this one disagree, the disagreement shows which abstraction matters.

| Cohort model (pipeline.py)                          | Agent-based model (this file)                                  |
|-----------------------------------------------------|----------------------------------------------------------------|
| Annual time step                                    | Monthly time step; births, deaths and attacks every month      |
| Groups re-formed every year at exactly g            | Persistent herds: calves join the mother's herd, herds split   |
|                                                     | above 2g and merge below g/2 (so sizes vary around g)          |
| Each group in an event footprint independently      | Events cover a contiguous block of a 20x20 torus; herds sit in |
|                                                     | patches, re-drawn monthly                                      |
| Predation hazard applied per group per year         | Discrete attacks per herd per month, Poisson(a P g^beta v / 12)|
|                                                     | each attack is one kill (or a multi-kill with p_multi_kill)    |
| Cluster fate solved once: one burial time, fixed k  | Carcass groups ("spots") tracked month by month. Destruction   |
| in the satiation term k^-sigma                      | per carcass uses the CURRENT count n^-sigma, so satiation      |
|                                                     | weakens as a pile is eaten down                                |
| Only flood/ash victims get fast burial              | A flood or ashfall also buries exposed carcasses already lying |
|                                                     | in its footprint (bystander burial)                            |
| Fate resolved analytically after the run            | Carcass processes continue for a tail period after the run     |

Shared on purpose: the parameter vocabulary (`pipeline.build_models`), the calibration that
turns predation_share / predator_equilibrium into an attack rate (`predation.calibrate`), and
the exact expected-yield formula for a buried site (`taphonomy.expected_given_buried`).
These are definitions and closed-form math, not model structure.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

import numpy as np

from dinosim.causes import ASH, BACKGROUND, FLOOD, N_CAUSES, PREDATION
from dinosim.pipeline import build_models
from dinosim.population import expected_stress_mortality
from dinosim.predation import calibrate
from dinosim.taphonomy import expected_given_buried

MONTHS = 12
DT = 1.0 / MONTHS
GRID = 20  # landscape is GRID x GRID patches on a torus
TAIL_YEARS = 40  # carcass processes keep running after the last death so every carcass resolves
BURYING_CAUSES = (FLOOD, ASH)


@dataclass
class Spots:
    """Exposed carcass groups. One spot = carcasses that died together at one place and time."""

    n: np.ndarray  # exposed carcasses remaining
    cause: np.ndarray
    patch: np.ndarray

    @classmethod
    def empty(cls) -> Spots:
        z = np.array([], dtype=np.int64)
        return cls(z, z.copy(), z.copy())

    def add(self, n: np.ndarray, cause: np.ndarray, patch: np.ndarray) -> None:
        keep = n > 0
        self.n = np.concatenate([self.n, n[keep]])
        self.cause = np.concatenate([self.cause, cause[keep]])
        self.patch = np.concatenate([self.patch, patch[keep]])

    def keep(self, mask: np.ndarray) -> None:
        self.n, self.cause, self.patch = self.n[mask], self.cause[mask], self.patch[mask]


class _Taphonomy:
    """Month-by-month burial and destruction of exposed carcasses for one species."""

    def __init__(self, tp, rng: np.random.Generator):
        self.tp = tp
        self.rng = rng
        self.spots = Spots.empty()
        self.buried_sites: list[np.ndarray] = []  # carcasses buried per site

    def add(self, n, cause, patch) -> None:
        self.spots.add(np.asarray(n, np.int64), np.asarray(cause, np.int64), np.asarray(patch, np.int64))

    def step(self, burying_patches: np.ndarray) -> None:
        """One month. `burying_patches`: bool per patch, True where a flood or ashfall happened."""
        s, tp, rng = self.spots, self.tp, self.rng
        if s.n.size == 0:
            return
        burial = tp.base_burial_rate * tp.cause_burial_multiplier[s.cause]
        # Bystander burial: a flood or ashfall buries exposed carcasses in its footprint as fast
        # as it buries its own victims (the largest of the flood and ash multipliers).
        fast = tp.base_burial_rate * max(tp.cause_burial_multiplier[FLOOD], tp.cause_burial_multiplier[ASH])
        burial = np.where(burying_patches[s.patch], np.maximum(burial, fast), burial)
        destroy = tp.scavenging_rate * tp.cause_scavenging_multiplier[s.cause] * s.n.astype(float) ** (-tp.satiation_sigma)

        # Exact for constant rates within the month: draw the burial time, carcasses are
        # destroyed independently until then (or until the month ends).
        with np.errstate(divide="ignore"):
            t_bury = np.where(burial > 0, rng.exponential(1.0, s.n.size) / burial, np.inf)
        buried_now = t_bury < DT
        exposure = destroy * np.minimum(t_bury, DT)
        s.n = rng.binomial(s.n, np.exp(-exposure))
        if buried_now.any():
            sites = s.n[buried_now]
            self.buried_sites.append(sites[sites > 0])
        s.keep(~buried_now & (s.n > 0))

    def expected(self) -> tuple[float, float]:
        """(expected specimens, expected discovered sites) over every buried site."""
        if not self.buried_sites:
            return 0.0, 0.0
        b = np.concatenate(self.buried_sites)
        tp = self.tp
        spec, sites = expected_given_buried(b, tp.preservation_prob, tp.discovery_prob, tp.discovery_gamma, tp.preservation_correlation)
        return float(spec.sum()), float(sites.sum())


class _Herds:
    """One species: persistent herds with positions, predators and carcass bookkeeping."""

    def __init__(self, g: int, n0: int, pop, cal, b0: float, tp, rng: np.random.Generator):
        self.g, self.pop, self.cal, self.b0, self.rng = g, pop, cal, b0, rng
        n_full, rem = divmod(n0, g)
        self.size = np.append(np.full(n_full, g, np.int64), [rem] if rem else []).astype(np.int64)
        self.patch = rng.integers(0, GRID * GRID, self.size.size)
        self.predators = int(round(cal.params.predator_equilibrium)) if cal.attack_rate > 0 else 0
        self.kills_this_year = 0
        self.taph = _Taphonomy(tp, rng)
        self.deaths_by_cause = np.zeros(N_CAUSES, np.int64)
        # Background mortality enters as a hazard, matching how `calibrate` defines the
        # predation share (h* / (h* + background) = predation_share).
        self.bg_month = pop.background_mortality / MONTHS

    @property
    def n(self) -> int:
        return int(self.size.sum())

    def _record(self, record: bool, n, cause, patch) -> None:
        n = np.asarray(n, np.int64)
        if record:
            np.add.at(self.deaths_by_cause, np.asarray(cause, np.int64), n)
            self.taph.add(n, cause, patch)

    def month(self, events: list[tuple[int, np.ndarray, float]], record: bool) -> None:
        rng = self.rng
        self.patch = rng.integers(0, GRID * GRID, self.size.size)  # herds range widely between months

        # Catastrophes: each herd inside a footprint loses Binomial(size, lethality); its dead form one spot.
        for cause, block, lethality in events:
            hit = np.flatnonzero(block[self.patch])
            if hit.size == 0:
                continue
            dead = rng.binomial(self.size[hit], lethality)
            self.size[hit] -= dead
            self._record(record, dead, np.full(dead.size, cause), self.patch[hit])

        # Predation: attacks per herd ~ Poisson(a P g^beta v(g) dt), so per-capita hazard is a P g^(beta-1) v(g).
        if self.predators > 0 and self.cal.attack_rate > 0 and self.size.size:
            p = self.cal.params
            g = self.size.astype(float)
            vig = 1.0 / (1.0 + p.vigilance_kappa * np.maximum(g - 1.0, 0.0))
            attacks = rng.poisson(self.cal.attack_rate * self.predators * g ** p.detectability_beta * vig * DT)
            herds = np.flatnonzero((attacks > 0) & (self.size > 0))
            for h in herds:  # few attacks per month, so a loop is cheap
                for _ in range(attacks[h]):
                    if self.size[h] == 0:
                        break
                    k = 1
                    if rng.random() < p.p_multi_kill:
                        k = int(min(self.size[h], 1 + rng.poisson(1.0)))  # ambush: several killed at one spot
                    self.size[h] -= k
                    self.kills_this_year += k
                    self._record(record, [k], [PREDATION], [self.patch[h]])

        # Background deaths: lone carcasses.
        bg = rng.binomial(self.size, -np.expm1(-self.bg_month))
        self.size -= bg
        lone = np.repeat(self.patch, bg)
        self._record(record, np.ones(lone.size, np.int64), np.full(lone.size, BACKGROUND), lone)

        alive = self.size > 0
        self.size, self.patch = self.size[alive], self.patch[alive]

    def births(self) -> None:
        """Monthly births, Beverton-Holt: per-capita rate b0 / (1 + N / N*)."""
        rng, n = self.rng, self.n
        births = rng.poisson(n * self.b0 * DT / (1.0 + n / self.pop.equilibrium_population)) if n > 0 else 0
        if self.g == 1:
            self.size = np.concatenate([self.size, np.ones(births, np.int64)])  # offspring disperse
        elif births and self.size.size:
            self.size += rng.multinomial(births, self.size / n)  # calves stay with the mother's herd
        elif births:
            self.size = np.array([births], np.int64)
        self.patch = rng.integers(0, GRID * GRID, self.size.size)

    def year_end(self) -> None:
        """Herd fission/fusion, then predators update from the year's kills."""
        rng = self.rng
        if self.g > 1 and self.size.size:
            self._fission_fusion()
            self.patch = rng.integers(0, GRID * GRID, self.size.size)

        p = self.cal.params
        if self.cal.attack_rate > 0:
            self.predators = int(rng.binomial(self.predators, p.predator_survival)
                                 + rng.poisson(self.cal.conversion * self.kills_this_year)
                                 + rng.poisson(self.cal.external_recruitment))
        self.kills_this_year = 0

    def _fission_fusion(self) -> None:
        g, rng = self.g, self.rng
        sizes = list(self.size)
        out, small = [], []
        for s in sizes:
            while s > 2 * g:  # split oversized herds into pieces of about g
                out.append(g)
                s -= g
            (small if s < g / 2 else out).append(s)
        rng.shuffle(small)
        acc = 0
        for s in small:  # merge small herds until each reaches g/2
            acc += s
            if acc >= g / 2:
                out.append(acc)
                acc = 0
        if acc:
            out.append(acc)
        self.size = np.array(out, np.int64)
        self.patch = self.rng.integers(0, GRID * GRID, self.size.size)


def _draw_year_events(stressors, rng: np.random.Generator) -> list[list[tuple[int, np.ndarray, float]]]:
    """Catastrophes for one year, by month. Each event covers a contiguous block of patches."""
    by_month: list[list] = [[] for _ in range(MONTHS)]
    for s in stressors:
        for _ in range(rng.poisson(s.rate)):
            if s.footprint <= 0:
                continue
            # Smallest square block covering at least the footprint, then thin the event so
            # the expected hit fraction equals the footprint exactly.
            side = int(min(np.ceil(np.sqrt(s.footprint) * GRID), GRID))
            if rng.random() > s.footprint / (side * side / (GRID * GRID)):
                continue
            block = np.zeros((GRID, GRID), bool)
            r, c = rng.integers(GRID), rng.integers(GRID)
            block[np.ix_((np.arange(side) + r) % GRID, (np.arange(side) + c) % GRID)] = True
            m = s.lethality if s.lethality in (0.0, 1.0) else rng.beta(s.lethality * s.lethality_concentration,
                                                                     (1 - s.lethality) * s.lethality_concentration)
            by_month[rng.integers(MONTHS)].append((s.cause, block.ravel(), float(m)))
    return by_month


def run_one_abm(row: Mapping[str, Any], seed: np.random.SeedSequence | int) -> dict[str, Any]:
    """Run one paired agent-based simulation; same outcome columns as pipeline.run_one where shared."""
    rng = np.random.default_rng(seed)
    m = build_models(row)
    pop, tp = m["population"], m["taphonomy"]
    cal = calibrate(m["predation"], pop.background_mortality, pop.equilibrium_population)
    # Continuous-time analogue of the cohort calibration: at N = N* the per-capita birth rate
    # b0 / 2 equals the total death hazard of a solitary animal.
    stress = expected_stress_mortality(m["stressors"])
    b0 = 2.0 * (pop.background_mortality + cal.equilibrium_hazard - np.log1p(-min(stress, 0.999999)))
    species = {"g": _Herds(m["group_size"], pop.equilibrium_population, pop, cal, b0, tp, rng),
               "s": _Herds(1, pop.equilibrium_population, pop, cal, b0, tp, rng)}

    for year in range(pop.years + TAIL_YEARS):
        alive = year < pop.years
        events = _draw_year_events(m["stressors"], rng) if alive else [[] for _ in range(MONTHS)]
        record = pop.burn_in_years <= year < pop.years
        for month in range(MONTHS):
            burying = np.zeros(GRID * GRID, bool)
            for cause, block, _ in events[month]:
                if cause in BURYING_CAUSES:
                    burying |= block
            for sp in species.values():
                if alive:
                    sp.month(events[month], record)
                    sp.births()
                sp.taph.step(burying)
        if alive:
            for sp in species.values():
                sp.year_end()

    out: dict[str, Any] = {}
    for tag, sp in species.items():
        deaths = int(sp.deaths_by_cause.sum())
        nonpred = sp.deaths_by_cause[PREDATION] + sp.deaths_by_cause[BACKGROUND]
        out[f"deaths_{tag}"] = deaths
        out[f"expected_specimens_{tag}"], out[f"expected_sites_{tag}"] = sp.taph.expected()
        out[f"predation_share_{tag}"] = float(sp.deaths_by_cause[PREDATION] / nonpred) if nonpred else np.nan
        out[f"catastrophe_share_{tag}"] = float(1 - nonpred / deaths) if deaths else np.nan
        out[f"final_pop_{tag}"] = sp.n
    rg = out["expected_specimens_g"] / out["deaths_g"] if out["deaths_g"] else np.nan
    rs = out["expected_specimens_s"] / out["deaths_s"] if out["deaths_s"] else np.nan
    out["R"] = float(rg / rs) if rs and rs > 0 else np.nan
    out["log_R"] = float(np.log(out["R"])) if out["R"] and out["R"] > 0 else np.nan
    return out
