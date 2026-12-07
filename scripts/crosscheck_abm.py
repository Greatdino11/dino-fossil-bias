"""Phase 6: run the agent-based model at a random subset of S1 points and compare with the cohort model.

    uv run python scripts/crosscheck_abm.py run       # ~6 scenarios x 200 points x 10 reps -> results/abm/
    uv run python scripts/crosscheck_abm.py compare   # -> results/tables/abm_crosscheck.md

The same 200 points (drawn from the first 5,000, which every ablation scenario shares) are run
under S0, S1, S2a, S2b, S2d and S2e, so the ABM gets its own verdict-style summary and its own
ablations, and every point can be compared one to one with the cohort model.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from dinosim.abm import run_one_abm
from dinosim.sampling import scenario_points
from dinosim.sweep import RESULTS_DIR, run_points

sys.path.insert(0, str(Path(__file__).parent))
from verdict import THRESH, boot_ci  # noqa: E402

N_POINTS, REPS = 200, 10
SCENARIOS = ["S1_full", "S0_null", "S2e_all_off", "S2a_no_catastrophes", "S2b_no_satiation", "S2d_no_predation_effects"]
OUT = RESULTS_DIR / "abm"
TABLES = RESULTS_DIR / "tables"
ABM_SEED = 20261208  # separate random streams from the cohort sweep


def point_ids() -> np.ndarray:
    return np.sort(np.random.default_rng(6).choice(5000, N_POINTS, replace=False))


def run() -> None:
    ids = point_ids()
    for sc in SCENARIOS:
        pts = scenario_points(sc, n_points=5000)
        pts = pts[pts["point_id"].isin(ids)]
        run_points(sc, pts, REPS, out_dir=OUT, master_seed=ABM_SEED, chunk_size=5, batch_points=N_POINTS, runner=run_one_abm)


def _pts(folder: Path) -> pd.Series:
    df = pd.read_parquet(folder, columns=["point_id", "log_R", "error"])
    return df[df["error"].isna()].groupby("point_id")["log_R"].mean()


def compare() -> None:
    ids = point_ids()
    rows, pair = [], {}
    for sc in SCENARIOS:
        abm = _pts(OUT / sc)
        coh = _pts(RESULTS_DIR / sc).reindex(ids)
        pair[sc] = (abm, coh)
        for model, s in (("ABM", abm), ("cohort", coh)):
            lo, hi = boot_ci(s.dropna().to_numpy())
            rows.append({"scenario": sc, "model": model, "points": s.notna().sum(), "median_R": np.exp(s.median()),
                         "ci_low": np.exp(lo), "ci_high": np.exp(hi), "share_R_gt_1.1": (s > THRESH).mean(),
                         "share_R_lt_1": (s < 0).mean()})
    summary = pd.DataFrame(rows).set_index(["scenario", "model"])

    abm1, coh1 = pair["S1_full"]
    d = (abm1 - coh1).dropna()
    agree = pd.Series({
        "points": len(d),
        "pearson_r_logR": np.corrcoef(abm1[d.index], coh1[d.index])[0, 1],
        "spearman_rho_logR": abm1[d.index].rank().corr(coh1[d.index].rank()),
        "median_diff_logR (ABM - cohort)": d.median(),
        "mean_diff_logR": d.mean(),
        "same_side_of_1.1": ((abm1[d.index] > THRESH) == (coh1[d.index] > THRESH)).mean(),
        "same_sign": (np.sign(abm1[d.index]) == np.sign(coh1[d.index])).mean(),
    }, name="S1 point-by-point agreement")

    kept = {}
    for sc in ("S2a_no_catastrophes", "S2b_no_satiation", "S2d_no_predation_effects", "S2e_all_off"):
        for model, i in (("ABM", 0), ("cohort", 1)):
            a, s1 = pair[sc][i], pair["S1_full"][i]
            common = a.dropna().index.intersection(s1.dropna().index)
            kept[(sc, model)] = a[common].median() / s1[common].median()
    kept = pd.Series(kept).unstack()

    TABLES.mkdir(parents=True, exist_ok=True)
    text = ("## Scenario summary (same 200 points)\n\n" + summary.to_markdown(floatfmt=".3f")
            + "\n\n## S1 agreement, point by point\n\n" + agree.to_frame().to_markdown(floatfmt=".3f")
            + "\n\n## Effect kept under each ablation\n\n" + kept.to_markdown(floatfmt=".2f") + "\n")
    (TABLES / "abm_crosscheck.md").write_text(text)
    pd.DataFrame({"abm": abm1, "cohort": coh1}).to_csv(TABLES / "abm_crosscheck_points.csv")
    print(text)


if __name__ == "__main__":
    {"run": run, "compare": compare}[sys.argv[1]]()
