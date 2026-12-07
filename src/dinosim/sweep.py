"""Run a scenario's points x replicates in parallel and save one Parquet file per scenario.

Seeding: run (point_id, replicate) always gets the same random stream, in every scenario.
So scenario comparisons are paired: same parameters (except the overrides) and same randomness.
"""

from __future__ import annotations

import time
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed

from dinosim.pipeline import run_one
from dinosim.sampling import scenario_points

MASTER_SEED = 20261207
RESULTS_DIR = Path(__file__).resolve().parents[2] / "results"


def _run_chunk(rows: list[dict], replicates: int, master_seed: int, runner=run_one) -> list[dict]:
    out = []
    for row in rows:
        for rep in range(replicates):
            seed = np.random.SeedSequence(master_seed, spawn_key=(int(row["point_id"]), rep))
            try:
                result = runner(row, seed)
                result["error"] = None
            except Exception as exc:  # keep the sweep alive; failures are recorded and counted
                result = {"error": f"{type(exc).__name__}: {exc}"}
            out.append({**row, "replicate": rep, **result})
    return out


def run_scenario(
    scenario: str,
    n_points: int | None = None,
    replicates: int | None = None,
    jobs: int = -1,
    out_dir: Path = RESULTS_DIR,
    master_seed: int = MASTER_SEED,
    chunk_size: int = 25,
    batch_points: int = 1000,
) -> pd.DataFrame:
    """Run a named scenario (config/scenarios.yaml); see run_points."""
    from dinosim.sampling import CONFIG_DIR, load_yaml

    sc = load_yaml(CONFIG_DIR / "scenarios.yaml")[scenario]
    points = scenario_points(scenario, n_points, seed=master_seed)
    return run_points(scenario, points, replicates or sc["replicates"], jobs, out_dir, master_seed, chunk_size, batch_points)


def run_points(
    name: str,
    points: pd.DataFrame,
    replicates: int,
    jobs: int = -1,
    out_dir: Path = RESULTS_DIR,
    master_seed: int = MASTER_SEED,
    chunk_size: int = 25,
    batch_points: int = 1000,
    runner=run_one,
) -> pd.DataFrame:
    """Run every row of `points` x replicates, writing out_dir/<name>/part-NNNNN.parquet
    every `batch_points` points.

    Resumable: parts that already exist are skipped, so a crashed or stopped sweep picks up
    where it left off. Read the whole set with pd.read_parquet(out_dir / name).
    """
    records = points.to_dict("records")
    scenario, scenario_dir = name, out_dir / name
    scenario_dir.mkdir(parents=True, exist_ok=True)

    start, n_runs, n_batches = time.perf_counter(), 0, -(-len(records) // batch_points)
    with Parallel(n_jobs=jobs) as parallel:
        for b, lo in enumerate(range(0, len(records), batch_points)):
            part = scenario_dir / f"part-{b:05d}.parquet"
            if part.exists():
                continue
            batch = records[lo : lo + batch_points]
            chunks = [batch[i : i + chunk_size] for i in range(0, len(batch), chunk_size)]
            results = parallel(delayed(_run_chunk)(c, replicates, master_seed, runner) for c in chunks)
            df = pd.DataFrame([r for chunk in results for r in chunk])
            df.insert(0, "scenario", scenario)
            tmp = part.with_suffix(".tmp")
            df.to_parquet(tmp, index=False)
            tmp.rename(part)  # atomic: a half-written part never looks finished
            n_runs += len(df)
            elapsed = time.perf_counter() - start
            print(f"{scenario}: batch {b + 1}/{n_batches} done, {n_runs:,} runs this session, "
                  f"{1000 * elapsed / n_runs:.1f} ms/run wall, {elapsed / 60:.1f} min", flush=True)

    df = pd.read_parquet(scenario_dir)
    print(f"{scenario}: complete, {len(df):,} runs, {df['error'].notna().sum()} errors -> {scenario_dir}", flush=True)
    return df
