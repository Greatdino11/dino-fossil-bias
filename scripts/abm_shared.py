"""Agent-based check of the shared-site-fate verdict (REPORT.md section 5.5) at rho = 1.

Runs the ABM on the cross-check's 200 points for the null and three ablations at rho = 1, and
compares the effect kept with the cohort model on the same points. The full model at rho = 1 is
results/abm/P1_rho1 (already run by preservation_corr.py abm).

    uv run python scripts/abm_shared.py run       # 4 scenarios x 200 points x 10 reps (~50 min)
    uv run python scripts/abm_shared.py compare   # -> results/tables/abm_shared.md
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from dinosim.abm import run_one_abm
from dinosim.sampling import scenario_points
from dinosim.sweep import RESULTS_DIR, run_points

sys.path.insert(0, str(Path(__file__).parent))
from crosscheck_abm import ABM_SEED, N_POINTS, REPS, point_ids  # noqa: E402
from verdict import THRESH  # noqa: E402

OUT = RESULTS_DIR / "abm"
TABLES = RESULTS_DIR / "tables"
FULL = "P1_rho1"
ABL = ["P2_rho1_S2a_no_catastrophes", "P2_rho1_S2b_no_satiation", "P2_rho1_S2d_no_predation_effects"]
NULL = "P2_rho1_S0_null"


def run() -> None:
    ids = point_ids()
    for sc in [NULL, *ABL]:
        pts = scenario_points(sc, n_points=5000)
        run_points(sc, pts[pts["point_id"].isin(ids)], REPS, out_dir=OUT, master_seed=ABM_SEED,
                   chunk_size=5, batch_points=N_POINTS, runner=run_one_abm)


def _pts(folder: Path) -> pd.Series:
    df = pd.read_parquet(folder, columns=["point_id", "log_R", "error"])
    return df[df["error"].isna()].groupby("point_id")["log_R"].mean()


def compare() -> None:
    ids = point_ids()
    rows = []
    full = {"ABM": _pts(OUT / FULL), "cohort": _pts(RESULTS_DIR / FULL).reindex(ids)}
    for sc in [FULL, NULL, *ABL]:
        r = {"scenario": sc}
        for model, base in (("ABM", OUT), ("cohort", RESULTS_DIR)):
            s = _pts(base / sc).reindex(ids).dropna()
            r[f"{model}_median_R"] = np.exp(s.median())
            r[f"{model}_share_gt_1.1"] = (s > THRESH).mean()
            f = full[model].dropna()
            common = s.index.intersection(f.index)
            r[f"{model}_kept"] = s[common].median() / f[common].median() if sc != NULL else np.nan
        a, c = _pts(OUT / sc), _pts(RESULTS_DIR / sc).reindex(ids)
        common = a.dropna().index.intersection(c.dropna().index)
        r["pearson_r"] = np.corrcoef(a[common], c[common])[0, 1] if sc != NULL else np.nan
        rows.append(r)
    out = pd.DataFrame(rows).set_index("scenario")
    TABLES.mkdir(parents=True, exist_ok=True)
    text = "## ABM check of the shared-site-fate verdict (rho = 1, 200 points)\n\n" + out.to_markdown(floatfmt=".3f") + "\n"
    (TABLES / "abm_shared.md").write_text(text)
    print(text)


if __name__ == "__main__":
    {"run": run, "compare": compare}[sys.argv[1]]()
