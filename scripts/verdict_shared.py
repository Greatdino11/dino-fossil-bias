"""Pre-registered verdict under shared site fate (rho = 0.5 and 1).

The full model at each rho is P1_rho05 / P1_rho1. Null check and ablations are the P2 scenarios on
the same 5,000 base points. S2c and S2e set gamma = 0, where expected specimens do not depend on
rho (tested identity), so the existing S2c/S2e runs serve at every rho.

Scored on all points and on the evidence-based subset (gamma 0.5-1, sigma 0-0.4, taken from each
base point's sampled values, so ablations that override sigma or gamma keep the same points).

    uv run python scripts/verdict_shared.py     # -> results/tables/verdict_shared.md
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from verdict import THRESH, boot_ci  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
TABLES = RESULTS / "tables"
RHOS = {"05": 0.5, "1": 1.0}
ABL = {"S2a_no_catastrophes": "P2_rho{r}_S2a_no_catastrophes", "S2b_no_satiation": "P2_rho{r}_S2b_no_satiation",
       "S2c_no_discovery_bonus": "S2c_no_discovery_bonus", "S2d_no_predation_effects": "P2_rho{r}_S2d_no_predation_effects",
       "S2e_all_off": "S2e_all_off"}


def pts(name: str) -> pd.Series:
    df = pd.read_parquet(RESULTS / name, columns=["point_id", "error", "log_R"])
    return df[df["error"].isna()].groupby("point_id")["log_R"].mean().dropna()


def score(full: pd.Series, null: pd.Series, abl: dict[str, pd.Series], keep: pd.Index) -> dict:
    f, n = full.reindex(keep).dropna(), null.reindex(keep).dropna()
    lo, hi = boot_ci(f.to_numpy())
    row = {"points": len(f), "median_R": np.exp(f.median()), "ci_low": np.exp(lo), "ci_high": np.exp(hi),
           "share_gt_1.1": (f > THRESH).mean(), "share_lt_1": (f < 0).mean(),
           "S0_share_gt_1.1": (n > THRESH).mean(), "S0_median_R": np.exp(n.median())}
    for name, a in abl.items():
        common = a.index.intersection(f.index)
        row[f"kept_{name[:3]}"] = a[common].median() / f[common].median()
    worst = min((k for k in row if k.startswith("kept_") and k != "kept_S2e"), key=row.get)
    share, ok_null = row["share_gt_1.1"], row["S0_share_gt_1.1"] < 0.05
    if lo <= 0 <= hi or row["share_lt_1"] > 0.5:
        v = "DOES NOT REPLICATE"
    elif share >= 0.75 and row[worst] >= 0.5:
        v = "REPLICATES"
    else:
        why = ([f"R > 1.1 in {share:.0%}"] if share < 0.75 else []) + \
              ([f"{worst[5:]} keeps {row[worst]:.0%}"] if row[worst] < 0.5 else [])
        v = "PARTIALLY (" + "; ".join(why) + ")"
    row["null_check"] = "PASS" if ok_null else "FAIL"
    row["verdict"] = v
    return row


def main() -> None:
    rows = []
    for r, rho in RHOS.items():
        full = pts(f"P1_rho{r}")
        null = pts(f"P2_rho{r}_S0_null")
        abl = {k: pts(v.format(r=r)) for k, v in ABL.items()}
        prm = pd.read_parquet(RESULTS / f"P1_rho{r}", columns=["point_id", "taphonomy.satiation_sigma",
                                                                "taphonomy.discovery_gamma"]).groupby("point_id").first()
        ev = prm.index[prm["taphonomy.discovery_gamma"].between(0.5, 1) & prm["taphonomy.satiation_sigma"].between(0, 0.4)]
        for subset, keep in (("all ranges", full.index.union(null.index)), ("gamma 0.5–1, sigma 0–0.4", ev)):
            rows.append({"rho": rho, "subset": subset, **score(full, null, abl, keep)})
    out = pd.DataFrame(rows).set_index(["rho", "subset"])
    TABLES.mkdir(parents=True, exist_ok=True)
    out.to_csv(TABLES / "verdict_shared.csv")
    text = "## Pre-registered verdict under shared site fate\n\n" + out.round(3).astype(str).T.to_markdown() + "\n"
    (TABLES / "verdict_shared.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
