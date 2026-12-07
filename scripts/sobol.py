"""Global sensitivity analysis: Sobol first-order (S1) and total-order (ST) indices of log R.

Uses a Saltelli design (SALib) over the S1_full parameter space, separate from the LHS sweep.

* Habitat is categorical, and burial / preservation ranges depend on it. Each enters as
  a quantile in [0, 1] mapped onto the chosen habitat's range, so every input is a real
  dimension of the design ("burial_rate_q", "preservation_q").
* Output per point = mean log R over `REPS` replicates (single-run noise is ~11% of the
  between-point variance in S1; averaging 2 replicates halves it).
* species.body_mass_kg is sampled but not used by any model: it acts as a dummy whose
  indices show the noise floor.

    uv run python scripts/sobol.py run        # ~80k runs, resumable -> results/sobol/
    uv run python scripts/sobol.py analyze    # -> results/tables/sobol.csv
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from SALib.analyze import sobol as sobol_analyze
from SALib.sample import sobol as sobol_sample

from dinosim.sampling import CONFIG_DIR, _transform, build_space, load_yaml
from dinosim.sweep import RESULTS_DIR, run_points

N = 1024
REPS = 2
NAME = "sobol"
HABITATS = ["floodplain", "upland", "coastal"]
PER_HABITAT = ("taphonomy.base_burial_rate.", "taphonomy.preservation_prob.")
TABLES = RESULTS_DIR / "tables"


def design():
    space = build_space(load_yaml(CONFIG_DIR / "params.yaml"))
    continuous = [k for k, v in space.items() if isinstance(v, dict) and v["dist"] != "choice"
                  and not k.startswith(PER_HABITAT)]
    names = continuous + ["taphonomy.habitat", "burial_rate_q", "preservation_q"]
    problem = {"num_vars": len(names), "names": names, "bounds": [[0.0, 1.0]] * len(names)}
    return space, continuous, problem


def build_points(u: np.ndarray, space: dict, continuous: list[str], names: list[str]) -> pd.DataFrame:
    cols = {k: (v if not isinstance(v, dict) else None) for k, v in space.items()}
    df = pd.DataFrame({k: [v] * len(u) for k, v in cols.items() if v is not None})
    for j, k in enumerate(continuous):
        df[k] = _transform(u[:, j], space[k])
    hab = _transform(u[:, names.index("taphonomy.habitat")], space["taphonomy.habitat"])
    df["taphonomy.habitat"] = hab
    for prefix, q in zip(PER_HABITAT, ("burial_rate_q", "preservation_q")):
        uq = u[:, names.index(q)]
        for h in HABITATS:  # only the chosen habitat's value is used by the model
            df[prefix + h] = _transform(uq, space[prefix + h])
    df.insert(0, "point_id", np.arange(len(u)))
    return df


def run() -> None:
    space, continuous, problem = design()
    u = sobol_sample.sample(problem, N, calc_second_order=False, seed=20261207)
    points = build_points(u, space, continuous, problem["names"])
    print(f"Saltelli design: {problem['num_vars']} inputs, {len(points):,} points x {REPS} replicates")
    run_points(NAME, points, REPS)


def analyze() -> pd.DataFrame:
    _, _, problem = design()
    df = pd.read_parquet(RESULTS_DIR / NAME, columns=["point_id", "log_R", "error"])
    assert df["error"].isna().all(), "failed runs in Sobol design"
    y = df.groupby("point_id")["log_R"].mean().sort_index()
    if y.isna().any():
        print(f"warning: {y.isna().sum()} points with undefined R, filled with the median")
        y = y.fillna(y.median())
    si = sobol_analyze.analyze(problem, y.to_numpy(), calc_second_order=False, seed=0)
    out = pd.DataFrame({k: si[k] for k in ("S1", "S1_conf", "ST", "ST_conf")}, index=problem["names"])
    out = out.sort_values("ST", ascending=False)
    TABLES.mkdir(parents=True, exist_ok=True)
    out.to_csv(TABLES / "sobol.csv")
    with pd.option_context("display.float_format", "{:.3f}".format, "display.width", 120):
        print(out)
    print(f"\nSum of first-order indices: {out['S1'].sum():.2f} (1 = purely additive; lower = interactions)")
    return out


if __name__ == "__main__":
    {"run": run, "analyze": analyze}[sys.argv[1]]()
