"""Re-score the shared-site-fate runs (P1) on evidence-based ranges of rho, gamma and sigma.

No new runs: gamma and sigma were sampled uniformly and independently (Latin hypercube), so a
subset of points is an exact sample of the narrower range. rho was run at 0, 0.5 and 1.

Evidence-based ranges (REPORT.md section 5.4):
  sigma  0-0.4   scavenger satiation (Handler 2021; Mason et al. 2026)
  gamma  0.5-1   discovery bonus: 0.5 = only the outcrop's cut through a spread-out bonebed is
                 exposed (exposed bone ~ sqrt(n)); 1 = each skeleton erodes out independently
                 (Royle & Nichols 2003 detection model)
  rho    0.5-1   site-level preservation: burial setting, not the carcass, sets preservation
                 (Behrensmeyer 1988; mass-death bonebeds such as Hilda, Eberth et al. 2010)

    uv run python scripts/evidence_ranges.py     # -> results/tables/evidence_ranges.md
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from preservation_corr import METRICS, SCEN, point_metrics  # noqa: E402
from verdict import THRESH, boot_ci  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
TABLES = RESULTS / "tables"
SUBSETS = {
    "all ranges": lambda s, g: np.ones(len(s), bool),
    "gamma 0.5–1": lambda s, g: g.between(0.5, 1.0),
    "gamma 0.5–1, sigma 0–0.4": lambda s, g: g.between(0.5, 1.0) & s.between(0, 0.4),
    "gamma 0–0.5 (weak bonus)": lambda s, g: g.between(0, 0.5),
}


def main() -> None:
    rows = []
    for sc, rho in SCEN.items():
        folder = RESULTS / sc
        prm = pd.read_parquet(folder, columns=["point_id", "taphonomy.satiation_sigma", "taphonomy.discovery_gamma"]) \
            .groupby("point_id").first()
        pm = point_metrics(folder)
        s, g = prm["taphonomy.satiation_sigma"].reindex(pm.index), prm["taphonomy.discovery_gamma"].reindex(pm.index)
        for name, f in SUBSETS.items():
            q = pm[np.asarray(f(s, g))]
            for m, label in METRICS.items():
                v = q[m].dropna()
                lo, hi = boot_ci(v.to_numpy())
                rows.append({"rho": rho, "subset": name, "metric": label, "points": len(v),
                             "median": np.exp(v.median()), "ci_low": np.exp(lo), "ci_high": np.exp(hi),
                             "share_gt_1.1": (v > THRESH).mean(), "share_lt_1": (v < 0).mean()})
    out = pd.DataFrame(rows).set_index(["subset", "metric", "rho"]).sort_index()
    TABLES.mkdir(parents=True, exist_ok=True)
    out.to_csv(TABLES / "evidence_ranges.csv")
    text = "## P1 runs re-scored on evidence-based ranges\n\n" + out.to_markdown(floatfmt=".3f") + "\n"
    (TABLES / "evidence_ranges.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
