"""Quick sanity summary of a (pilot) sweep. Not the full analysis — that's Phase 8.

    uv run python scripts/pilot_summary.py results/pilot
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

KEY_PARAMS = [
    "species.group_size", "taphonomy.satiation_sigma", "taphonomy.discovery_gamma",
    "predation.detectability_beta", "predation.vigilance_kappa", "predation.predator_specialization",
    "taphonomy.cause_scavenging_multiplier.predation", "predation.predation_share",
    "stressors.flood.rate", "stressors.drought.rate", "species.equilibrium_population",
]


def cluster_bootstrap_median(df: pd.DataFrame, n_boot: int = 2000, seed: int = 0) -> tuple[float, float]:
    """95% CI for median log R, resampling whole parameter points (replicates stay together)."""
    rng = np.random.default_rng(seed)
    groups = [g["log_R"].dropna().to_numpy() for _, g in df.groupby("point_id")]
    meds = [np.median(np.concatenate([groups[i] for i in rng.integers(0, len(groups), len(groups))])) for _ in range(n_boot)]
    return tuple(np.percentile(meds, [2.5, 97.5]))


def main(folder: Path) -> None:
    paths = sorted([*folder.glob("*.parquet"), *(d for d in folder.iterdir() if d.is_dir())])
    frames = {p.stem: pd.read_parquet(p) for p in paths}
    print("\n=== Representation ratio by scenario (R = gregarious / solitary per-capita fossil yield) ===")
    for name, df in frames.items():
        ok = df[df["error"].isna()]
        lr = ok["log_R"]
        lo, hi = cluster_bootstrap_median(ok)
        print(f"\n{name}: {len(df):,} runs, {df['error'].notna().sum()} errors, "
              f"{lr.isna().mean():.1%} R undefined, extinctions g/s {ok['extinct_g'].mean():.1%}/{ok['extinct_s'].mean():.1%}")
        print(f"  median R = {np.exp(lr.median()):.3f}  (95% CI {np.exp(lo):.3f} – {np.exp(hi):.3f})")
        print(f"  share of runs with R > 1: {(lr > 0).mean():.1%}   R > 1.1: {(lr > np.log(1.1)).mean():.1%}   "
              f"R < 0.9: {(lr < np.log(0.9)).mean():.1%}")
        print(f"  realized-specimen R agrees with expected-specimen R (Spearman): "
              f"{spearmanr(ok['R'], ok['R_realized'], nan_policy='omit').statistic:.2f}")
        if ok["replicate"].nunique() > 1:
            pt = ok.groupby("point_id")["log_R"].mean()
            print(f"  POINT-LEVEL ({ok['replicate'].nunique()} replicates/point, {len(pt):,} points): "
                  f"median R = {np.exp(pt.median()):.3f}, R > 1.1 in {(pt > np.log(1.1)).mean():.1%} of points, "
                  f"R < 1 in {(pt < 0).mean():.1%}")

    if "S1_full" in frames:
        ok = frames["S1_full"].query("error.isna()")
        print("\n=== S1_full: Spearman correlation of log R with key parameters ===")
        rows = [(p, spearmanr(ok[p], ok["log_R"], nan_policy="omit").statistic) for p in KEY_PARAMS]
        for p, rho in sorted(rows, key=lambda r: -abs(r[1])):
            print(f"  {p:50s} {rho:+.2f}")


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "results/pilot"))
