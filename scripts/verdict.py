"""Apply the pre-registered replication criteria (PLAN.md section 3) to the full sweep.

    uv run python scripts/verdict.py            # reads results/<scenario>/
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

THRESH = np.log(1.1)
ABLATIONS = ["S2a_no_catastrophes", "S2b_no_satiation", "S2c_no_discovery_bonus", "S2d_no_predation_effects", "S2e_all_off"]


def point_level(df: pd.DataFrame) -> pd.Series:
    ok = df[df["error"].isna()]
    return ok.groupby("point_id")["log_R"].mean()


def boot_ci(values: np.ndarray, stat=np.median, n=4000, seed=0) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(values), (n, len(values)))
    return tuple(np.percentile(stat(values[idx], axis=1), [2.5, 97.5]))


def main(folder: Path) -> None:
    data = {d.name: pd.read_parquet(d) for d in sorted(folder.iterdir()) if d.is_dir() and any(d.glob("part-*.parquet"))}
    pts = {k: point_level(v) for k, v in data.items()}

    print("=== Point-level results (R per point = geometric mean over replicates) ===")
    print(f"{'scenario':28s} {'points':>7s} {'undef%':>7s} {'median R':>9s} {'95% CI':>17s} {'R>1.1':>7s} {'R<1':>6s} {'R<0.9':>6s}")
    for name, s in pts.items():
        undefined = data[name]["log_R"].isna().mean()
        lo, hi = boot_ci(s.to_numpy())
        print(f"{name:28s} {len(s):7,d} {undefined:7.1%} {np.exp(s.median()):9.3f} "
              f"   {np.exp(lo):.3f}–{np.exp(hi):.3f} {(s > THRESH).mean():7.1%} {(s < 0).mean():6.1%} {(s < -THRESH).mean():6.1%}")

    s1, s0 = pts["S1_full"], pts["S0_null"]
    print("\n=== Ablations: paired against the SAME S1 points (common random numbers) ===")
    s1_med = s1.median()
    worst = None
    for name in ABLATIONS:
        a = pts[name]
        common = a.index.intersection(s1.index)
        diff = (a[common] - s1[common]).to_numpy()
        lo, hi = boot_ci(diff, stat=np.mean)
        kept = a[common].median() / s1[common].median()
        print(f"{name:28s} median R {np.exp(a.median()):.3f} | mean change in log R vs S1 {diff.mean():+.3f} "
              f"(95% CI {lo:+.3f} to {hi:+.3f}) | effect kept: {kept:.0%}")
        if name != "S2e_all_off" and (worst is None or kept < worst[1]):
            worst = (name, kept)

    print("\n=== Pre-registered verdict ===")
    lo, hi = boot_ci(s1.to_numpy())
    share = (s1 > THRESH).mean()
    false_pos = (s0 > THRESH).mean()
    print(f"Validity check: S0 points flagged R > 1.1: {false_pos:.1%} (must be < 5%) -> {'PASS' if false_pos < 0.05 else 'FAIL'}")
    print(f"S1 median R {np.exp(s1_med):.3f}, CI {np.exp(lo):.3f}–{np.exp(hi):.3f} (excludes 1: {lo > 0})")
    print(f"S1 points with R > 1.1: {share:.1%} (need >= 75%)")
    print(f"Ablation that removes the most effect: {worst[0]} keeps {worst[1]:.0%} (single-assumption if < 50%)")
    if lo <= 0 <= hi or (s1 < 0).mean() > 0.5:
        verdict = "DOES NOT REPLICATE"
    elif share >= 0.75 and worst[1] >= 0.5:
        verdict = "REPLICATES"
    else:
        reasons = []
        if share < 0.75:
            reasons.append(f"R > 1.1 in only {share:.0%} of points")
        if worst[1] < 0.5:
            reasons.append(f"{worst[0]} removes most of the effect")
        verdict = "PARTIALLY REPLICATES (" + "; ".join(reasons) + ")"
    print(f"\nVERDICT: {verdict}")


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "results"))
