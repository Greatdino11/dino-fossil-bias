"""Re-apply the pre-registered verdict with scavenger satiation (sigma) constrained by evidence.

No new runs are needed. The S1 Latin hypercube samples sigma uniformly on [-0.3, 0.6],
independently of every other parameter, so the S1 points whose sigma falls in [lo, hi] are
a random sample of the parameter space with sigma ~ U(lo, hi). Ablation scenarios share
point ids (and random streams) with S1, so they are subset by the S1 point's sigma, which
also works for S2b, where sigma itself is fixed at 0.

    uv run python scripts/sigma_constrained.py            # primary range and sensitivity ranges
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from verdict import ABLATIONS, THRESH, boot_ci  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
TABLES = RESULTS / "tables"
SIGMA = "taphonomy.satiation_sigma"

# (label, low, high). The primary range is argued in REPORT.md section 5.1.
RANGES = [
    ("primary: sigma 0-0.4 (evidence-based)", 0.0, 0.4),
    ("weathering-dominated: sigma 0-0.2", 0.0, 0.2),
    ("scavenger-dominated: sigma 0.2-0.6", 0.2, 0.6),
    ("v2 full sweep: sigma -0.3-0.6", -0.3, 0.6),
]


def load(name: str) -> pd.Series:
    df = pd.read_parquet(RESULTS / name, columns=["point_id", "log_R", "error"])
    return df[df["error"].isna()].groupby("point_id")["log_R"].mean()


def main() -> None:
    sig = pd.read_parquet(RESULTS / "S1_full", columns=["point_id", SIGMA]).groupby("point_id")[SIGMA].first()
    s1_all = load("S1_full")
    abl_all = {a: load(a) for a in ABLATIONS}
    rows = []
    for label, lo, hi in RANGES:
        keep = sig.index[(sig >= lo) & (sig <= hi)]
        s1 = s1_all.reindex(keep).dropna()
        ci_lo, ci_hi = boot_ci(s1.to_numpy())
        share = (s1 > THRESH).mean()
        row = {"range": label, "points": len(s1), "median_R": np.exp(s1.median()),
               "ci_low": np.exp(ci_lo), "ci_high": np.exp(ci_hi),
               "share_R_gt_1.1": share, "share_R_lt_1": (s1 < 0).mean()}
        worst = None
        for a, v in abl_all.items():
            common = v.index.intersection(s1.index)
            kept = v[common].median() / s1[common].median()
            row[f"kept_{a.split('_')[0]}"] = kept
            if a != "S2e_all_off" and (worst is None or kept < worst[1]):
                worst = (a, kept)
        if ci_lo <= 0 <= ci_hi or (s1 < 0).mean() > 0.5:
            verdict = "does not replicate"
        elif share >= 0.75 and worst[1] >= 0.5:
            verdict = "replicates"
        else:
            verdict = "partially replicates"
        row["weakest_ablation"] = f"{worst[0].split('_')[0]} ({worst[1]:.0%})"
        row["verdict"] = verdict
        rows.append(row)
    out = pd.DataFrame(rows).set_index("range")
    TABLES.mkdir(parents=True, exist_ok=True)
    out.to_csv(TABLES / "sigma_constrained.csv")
    (TABLES / "sigma_constrained.md").write_text(out.to_markdown(floatfmt=".3f") + "\n")
    with pd.option_context("display.width", 200, "display.max_columns", 20, "display.float_format", "{:.3f}".format):
        print(out)


if __name__ == "__main__":
    main()
