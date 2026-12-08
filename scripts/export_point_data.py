"""Export compact point-level results for archiving -> results/point_level/*.csv.gz.

The raw run-level parquet files (~430 MB, one row per replicate) are not in git. This writes one
row per parameter point and scenario: the sampled parameters plus the replicate means of every
outcome used in the paper (log ratios, expected specimens and sites, deaths). Every table in the
paper can be recomputed from these files.

    uv run python scripts/export_point_data.py
"""

from pathlib import Path

import numpy as np
import pandas as pd

RESULTS = Path(__file__).resolve().parents[1] / "results"
OUT = RESULTS / "point_level"
OUTCOMES = ["log_R", "expected_specimens_g", "expected_specimens_s", "expected_sites_g", "expected_sites_s",
            "deaths_g", "deaths_s", "mean_pop_g", "mean_pop_s"]


def export(folder: Path, name: str) -> None:
    df = pd.read_parquet(folder)
    df = df[df["error"].isna()] if "error" in df else df
    params = [c for c in df.columns if "." in c]  # sampled parameters are dotted names
    outs = [c for c in OUTCOMES if c in df.columns]
    agg = {c: "first" for c in params} | {c: "mean" for c in outs}
    p = df.groupby("point_id").agg(agg)
    p["replicates"] = df.groupby("point_id").size()
    with np.errstate(divide="ignore", invalid="ignore"):
        if {"expected_sites_g", "expected_sites_s"} <= set(df.columns):
            occ = np.log((df["expected_sites_g"] / df["deaths_g"]) / (df["expected_sites_s"] / df["deaths_s"]))
            p["log_R_sites_per_death"] = occ.replace([np.inf, -np.inf], np.nan).groupby(df["point_id"]).mean()
    p.to_csv(OUT / f"{name}.csv.gz", float_format="%.6g")
    print(f"{name}: {len(p)} points")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for d in sorted(RESULTS.iterdir()):
        if d.is_dir() and any(d.glob("part-*.parquet")):
            export(d, d.name)
    for d in sorted((RESULTS / "abm").iterdir()):
        if d.is_dir() and any(d.glob("part-*.parquet")):
            export(d, f"abm_{d.name}")


if __name__ == "__main__":
    main()
