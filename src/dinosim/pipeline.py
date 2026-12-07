"""One paired run: a row of sampled parameters -> one row of outcomes.

params row (dotted paths, as produced by sampling.py)
  -> Model B + C population loop for a gregarious species and its solitary twin
  -> Model A taphonomy on each species' recorded death clusters
  -> R and diagnostics
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import numpy as np

from dinosim.causes import BACKGROUND, CAUSE_CODES, N_CAUSES, PREDATION
from dinosim.metrics import representation_ratio
from dinosim.population import PopulationParams, SpeciesRecord, simulate_pair
from dinosim.predation import PredationParams
from dinosim.stressors import Stressor
from dinosim.taphonomy import TaphonomyParams, fossilize

STRESSOR_NAMES = ("flood", "drought", "ash", "disease")


def _cause_array(row: Mapping[str, Any], prefix: str) -> np.ndarray:
    arr = np.ones(N_CAUSES)
    for name, code in CAUSE_CODES.items():
        key = f"{prefix}.{name}"
        if key in row:
            arr[code] = float(row[key])
    return arr


def build_models(row: Mapping[str, Any]) -> dict[str, Any]:
    """Turn a flat parameter row into the model parameter objects."""
    habitat = row["taphonomy.habitat"]
    return dict(
        group_size=max(1, int(round(row["species.group_size"]))),
        population=PopulationParams(
            equilibrium_population=int(round(row["species.equilibrium_population"])),
            background_mortality=float(row["species.background_mortality"]),
            years=int(row["simulation.years"]),
            burn_in_years=int(row["simulation.burn_in_years"]),
        ),
        predation=PredationParams(
            predation_share=float(row["predation.predation_share"]),
            predator_equilibrium=float(row["predation.predator_equilibrium"]),
            predator_survival=float(row["predation.predator_survival"]),
            detectability_beta=float(row["predation.detectability_beta"]),
            vigilance_kappa=float(row["predation.vigilance_kappa"]),
            p_multi_kill=float(row["predation.p_multi_kill"]),
            predator_specialization=float(row["predation.predator_specialization"]),
        ),
        stressors=[
            Stressor(
                cause=CAUSE_CODES[name],
                rate=float(row[f"stressors.{name}.rate"]),
                footprint=float(row[f"stressors.{name}.footprint"]),
                lethality=float(row[f"stressors.{name}.lethality"]),
            )
            for name in STRESSOR_NAMES
        ],
        taphonomy=TaphonomyParams(
            base_burial_rate=float(row[f"taphonomy.base_burial_rate.{habitat}"]),
            cause_burial_multiplier=_cause_array(row, "taphonomy.cause_burial_multiplier"),
            cause_scavenging_multiplier=_cause_array(row, "taphonomy.cause_scavenging_multiplier"),
            scavenging_rate=float(row["taphonomy.scavenging_rate"]),
            satiation_sigma=float(row["taphonomy.satiation_sigma"]),
            preservation_prob=float(row[f"taphonomy.preservation_prob.{habitat}"]),
            discovery_prob=float(row["taphonomy.discovery_prob"]),
            discovery_gamma=float(row["taphonomy.discovery_gamma"]),
            preservation_correlation=float(row.get("taphonomy.preservation_correlation", 0.0)),
        ),
    )


def _species_outcomes(rec: SpeciesRecord, tp: TaphonomyParams, burn_in: int, rng: np.random.Generator, tag: str) -> dict:
    fossils = fossilize(rec.cluster_sizes, rec.causes, tp, rng)
    nonpred = rec.deaths_by_cause[PREDATION] + rec.deaths_by_cause[BACKGROUND]
    return {
        f"deaths_{tag}": rec.deaths,
        f"specimens_{tag}": fossils.total_specimens,
        f"expected_specimens_{tag}": fossils.total_expected_specimens,
        f"expected_sites_{tag}": fossils.total_expected_sites,
        f"sites_{tag}": fossils.total_sites,
        f"detected_{tag}": fossils.detected,
        f"mean_pop_{tag}": float(rec.population[burn_in:].mean()),
        f"mean_predators_{tag}": float(rec.predators[burn_in:].mean()),
        f"predation_share_{tag}": float(rec.deaths_by_cause[PREDATION] / nonpred) if nonpred else np.nan,
        f"catastrophe_share_{tag}": float(1 - nonpred / rec.deaths) if rec.deaths else np.nan,
        f"mean_cluster_{tag}": float(rec.cluster_sizes.mean()) if rec.cluster_sizes.size else np.nan,
        f"extinct_{tag}": rec.extinct,
    }


def run_one(row: Mapping[str, Any], seed: np.random.SeedSequence | int) -> dict[str, Any]:
    """Run one paired simulation and return its outcome row."""
    rng = np.random.default_rng(seed)
    m = build_models(row)
    greg, sol = simulate_pair(m["group_size"], m["population"], m["predation"], m["stressors"], rng)
    burn_in = m["population"].burn_in_years
    out = {**_species_outcomes(greg, m["taphonomy"], burn_in, rng, "g"), **_species_outcomes(sol, m["taphonomy"], burn_in, rng, "s")}

    # Headline metric uses expected specimens (low noise); the realized-specimen version is kept too.
    out["R"] = float(representation_ratio(out["expected_specimens_g"], out["deaths_g"], out["expected_specimens_s"], out["deaths_s"]))
    out["R_realized"] = float(representation_ratio(out["specimens_g"], out["deaths_g"], out["specimens_s"], out["deaths_s"]))
    out["log_R"] = float(np.log(out["R"])) if out["R"] > 0 else np.nan
    return out
