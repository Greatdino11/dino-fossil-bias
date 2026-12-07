"""Shared site fate and occurrence counts.

Compares three counting units across intra-site preservation correlation rho = 0, 0.5, 1:
  * R          specimens per death (headline)
  * R_count    total specimens (raw count)
  * R_occ      discovered SITES per death (an occurrence count, as in locality-based databases)
  * R_occ_count total discovered sites

    uv run python scripts/preservation_corr.py abm       # ABM confirmation at rho 0 and 1 (200 points)
    uv run python scripts/preservation_corr.py analyze   # -> results/tables/preservation_corr.md
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from dinosim.abm import run_one_abm
from dinosim.sampling import scenario_points
from dinosim.sweep import RESULTS_DIR, run_points

sys.path.insert(0, str(Path(__file__).parent))
from crosscheck_abm import ABM_SEED, point_ids  # noqa: E402
from verdict import THRESH, boot_ci  # noqa: E402

SCEN = {"P1_rho0": 0.0, "P1_rho05": 0.5, "P1_rho1": 1.0}
TABLES = RESULTS_DIR / "tables"
METRICS = {"R": "specimens per death", "R_count": "total specimens",
           "R_occ": "sites per death", "R_occ_count": "total sites"}


def point_metrics(folder: Path) -> pd.DataFrame:
    cols = ["point_id", "error", "expected_specimens_g", "expected_specimens_s", "expected_sites_g",
            "expected_sites_s", "deaths_g", "deaths_s"]
    df = pd.read_parquet(folder, columns=cols)
    df = df[df["error"].isna()]
    with np.errstate(divide="ignore", invalid="ignore"):
        out = pd.DataFrame({
            "point_id": df["point_id"],
            "R": np.log((df["expected_specimens_g"] / df["deaths_g"]) / (df["expected_specimens_s"] / df["deaths_s"])),
            "R_count": np.log(df["expected_specimens_g"] / df["expected_specimens_s"]),
            "R_occ": np.log((df["expected_sites_g"] / df["deaths_g"]) / (df["expected_sites_s"] / df["deaths_s"])),
            "R_occ_count": np.log(df["expected_sites_g"] / df["expected_sites_s"]),
        }).replace([np.inf, -np.inf], np.nan)
    return out.groupby("point_id").mean()


def abm() -> None:
    ids = point_ids()
    for sc in ("P1_rho0", "P1_rho1"):
        pts = scenario_points(sc, n_points=5000)
        run_points(sc, pts[pts["point_id"].isin(ids)], 10, out_dir=RESULTS_DIR / "abm", master_seed=ABM_SEED,
                   chunk_size=5, batch_points=200, runner=run_one_abm)


def analyze() -> None:
    sigma = pd.read_parquet(RESULTS_DIR / "S1_full", columns=["point_id", "taphonomy.satiation_sigma"]) \
        .groupby("point_id")["taphonomy.satiation_sigma"].first()
    pts = {sc: point_metrics(RESULTS_DIR / sc) for sc in SCEN if any((RESULTS_DIR / sc).glob("part-*.parquet"))}
    rows = []
    for sc, p in pts.items():
        for subset, mask in (("all sigma", None), ("sigma 0–0.4", sigma.reindex(p.index).between(0, 0.4))):
            q = p if mask is None else p[mask]
            for m, label in METRICS.items():
                v = q[m].dropna()
                lo, hi = boot_ci(v.to_numpy())
                rows.append({"rho": SCEN[sc], "sigma": subset, "metric": label, "points": len(v),
                             "median": np.exp(v.median()), "ci_low": np.exp(lo), "ci_high": np.exp(hi),
                             "share_gt_1.1": (v > THRESH).mean(), "share_lt_1": (v < 0).mean()})
    out = pd.DataFrame(rows).set_index(["rho", "sigma", "metric"])

    # Paired change from rho = 0 on the same points (common random numbers up to the preservation draw).
    paired = []
    if "P1_rho0" in pts:
        base = pts["P1_rho0"]
        for sc in ("P1_rho05", "P1_rho1"):
            if sc not in pts:
                continue
            for m, label in METRICS.items():
                d = (pts[sc][m] - base[m]).dropna().to_numpy()
                lo, hi = boot_ci(d, stat=np.mean)
                paired.append({"rho": SCEN[sc], "metric": label, "mean_dlog": d.mean(), "ci_low": lo, "ci_high": hi})
    paired = pd.DataFrame(paired)

    # ABM confirmation.
    abm_rows = []
    for sc in ("P1_rho0", "P1_rho1"):
        a_dir = RESULTS_DIR / "abm" / sc
        if any(a_dir.glob("part-*.parquet")) and sc in pts:
            a = point_metrics(a_dir)
            c = pts[sc].reindex(a.index)
            for m, label in METRICS.items():
                common = a[m].dropna().index.intersection(c[m].dropna().index)
                abm_rows.append({"rho": SCEN[sc], "metric": label, "points": len(common),
                                 "ABM_median": np.exp(a.loc[common, m].median()),
                                 "cohort_median": np.exp(c.loc[common, m].median()),
                                 "pearson_r": np.corrcoef(a.loc[common, m], c.loc[common, m])[0, 1]})
    abm_tab = pd.DataFrame(abm_rows)

    TABLES.mkdir(parents=True, exist_ok=True)
    out.to_csv(TABLES / "preservation_corr.csv")
    text = ("## Point-level medians by counting unit and shared site fate (rho)\n\n" + out.to_markdown(floatfmt=".3f")
            + "\n\n## Paired change from rho = 0 (mean change in log ratio)\n\n"
            + (paired.to_markdown(index=False, floatfmt=".3f") if len(paired) else "(not run)")
            + "\n\n## Agent-based confirmation (same 200 points)\n\n"
            + (abm_tab.to_markdown(index=False, floatfmt=".3f") if len(abm_tab) else "(not run)") + "\n")
    (TABLES / "preservation_corr.md").write_text(text)
    print(text)


if __name__ == "__main__":
    {"abm": abm, "analyze": analyze}[sys.argv[1]]()
