"""How the result depends on whether groups can ATTRACT predators (beta > 1).

v2: S1 has beta ~ U[0, 1.5]. R1_beta_protective restricts it to U[0, 1] (the v1 range) on the
same base points; S2d removes group effects on predation. Not part of the verdict.

    uv run python scripts/robustness_beta.py
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from verdict import THRESH, boot_ci  # noqa: E402

BETA = "predation.detectability_beta"


def points(df: pd.DataFrame) -> pd.DataFrame:
    ok = df[df["error"].isna()]
    cols = [BETA, "species.group_size", "predation.predation_share", "predation.vigilance_kappa"]
    return ok.groupby("point_id").agg(log_R=("log_R", "mean"), **{c: (c, "first") for c in cols})


def line(name: str, s: pd.Series) -> str:
    lo, hi = boot_ci(s.to_numpy())
    return (f"{name:34s} {len(s):6,d}  median R {np.exp(s.median()):.3f} ({np.exp(lo):.3f}–{np.exp(hi):.3f})  "
            f"R>1.1 {(s > THRESH).mean():6.1%}  R<1 {(s < 0).mean():6.1%}")


def main(folder: Path) -> None:
    s1_all = points(pd.read_parquet(folder / "S1_full"))
    r1 = points(pd.read_parquet(folder / "R1_beta_protective"))
    s1 = s1_all.loc[s1_all.index.isin(r1.index)]
    s2d = points(pd.read_parquet(folder / "S2d_no_predation_effects"))

    print("=== Same 5,000 base points ===")
    print(line("S1 (beta 0–1.5, v2 main)", s1["log_R"]))
    print(line("R1 (beta 0–1, groups only protect)", r1["log_R"]))
    print(line("S2d (no group effect on predation)", s2d["log_R"]))
    print(f"\nVerdict rule applied to R1: R>1.1 in {(r1['log_R'] > THRESH).mean():.0%} of points (need >= 75%)")

    print("\n=== S1 (all 50,000 points) by beta ===")
    bins = [0, 0.5, 0.9, 1.1, 1.25, 1.5]
    for iv, g in s1_all.groupby(pd.cut(s1_all[BETA], bins), observed=True):
        print(line(f"beta in {iv}", g["log_R"]))

    print("\n=== S1, beta > 1 only, by group size ===")
    hi = s1_all[s1_all[BETA] > 1]
    for iv, g in hi.groupby(pd.qcut(hi["species.group_size"], 4), observed=True):
        print(line(f"group size {iv}", g["log_R"]))


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "results"))
