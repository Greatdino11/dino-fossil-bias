"""Raw fossil counts: does the gregarious species leave more fossils in total, not just per death?

R (the headline metric) is fossils per death, so it ignores population size. Both species of a
pair share the same carrying capacity (equilibrium_population), but the gregarious species loses
fewer animals to predators, so it can hold a larger population and produce more deaths. The
raw-count ratio

    R_count = expected_specimens_g / expected_specimens_s
            = R  x  (deaths_g / deaths_s)
            = R  x  (mean population ratio)  x  (per-capita death rate ratio)

is what a collector would see. No new runs are needed: every quantity is saved in the sweep.

    uv run python scripts/abundance.py      # -> results/tables/abundance.md
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from verdict import ABLATIONS, THRESH, boot_ci  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
TABLES = RESULTS / "tables"
COLS = ["point_id", "error", "log_R", "expected_specimens_g", "expected_specimens_s",
        "deaths_g", "deaths_s", "mean_pop_g", "mean_pop_s", "taphonomy.satiation_sigma"]
SCENARIOS = ["S0_null", "S1_full", *ABLATIONS, "S3_adversarial"]


def point_table(name: str) -> pd.DataFrame:
    df = pd.read_parquet(RESULTS / name, columns=COLS)
    df = df[df["error"].isna()].copy()
    with np.errstate(divide="ignore", invalid="ignore"):
        df["log_Rcount"] = np.log(df["expected_specimens_g"] / df["expected_specimens_s"])
        df["log_deaths"] = np.log(df["deaths_g"] / df["deaths_s"])
        if "mean_pop_g" in df:
            df["log_pop"] = np.log(df["mean_pop_g"] / df["mean_pop_s"])
    df = df.replace([np.inf, -np.inf], np.nan)
    agg = {c: "mean" for c in ("log_R", "log_Rcount", "log_deaths", "log_pop") if c in df}
    if "taphonomy.satiation_sigma" in df:
        agg["taphonomy.satiation_sigma"] = "first"
    return df.groupby("point_id").agg(agg)


def summarize(label: str, p: pd.DataFrame) -> dict:
    rc = p["log_Rcount"].dropna()
    lo, hi = boot_ci(rc.to_numpy())
    row = {"set": label, "points": len(rc),
           "median_R_per_death": np.exp(p["log_R"].median()),
           "median_R_count": np.exp(rc.median()), "ci_low": np.exp(lo), "ci_high": np.exp(hi),
           "share_Rcount_gt_1.1": (rc > THRESH).mean(), "share_Rcount_lt_1": (rc < 0).mean(),
           "median_deaths_ratio": np.exp(p["log_deaths"].median())}
    if "log_pop" in p:
        row["median_population_ratio"] = np.exp(p["log_pop"].median())
    return row


def main() -> None:
    pts = {s: point_table(s) for s in SCENARIOS if (RESULTS / s).exists()}
    s1 = pts["S1_full"]
    rows = [summarize(s, p) for s, p in pts.items()]
    sig = s1["taphonomy.satiation_sigma"]
    rows.append(summarize("S1, sigma 0–0.4 (evidence-based)", s1[(sig >= 0) & (sig <= 0.4)]))
    out = pd.DataFrame(rows).set_index("set")

    # Paired ablations on the raw-count scale (same points, same random streams).
    kept = {}
    for name in ABLATIONS:
        a = pts[name]["log_Rcount"].dropna()
        common = a.index.intersection(s1["log_Rcount"].dropna().index)
        kept[name] = a[common].median() / s1.loc[common, "log_Rcount"].median()
    out["effect_kept_vs_S1"] = pd.Series(kept)

    # Share of the S1 raw-count effect that comes from more deaths rather than better recording.
    share_from_deaths = s1["log_deaths"].median() / s1["log_Rcount"].median()

    # Cross-check with the agent-based model where it was run.
    abm_dir = RESULTS / "abm" / "S1_full"
    abm_line = ""
    if abm_dir.exists():
        a = pd.read_parquet(abm_dir, columns=["point_id", "error", "expected_specimens_g", "expected_specimens_s", "deaths_g", "deaths_s"])
        a = a[a["error"].isna()]
        with np.errstate(divide="ignore", invalid="ignore"):
            a["lrc"] = np.log(a["expected_specimens_g"] / a["expected_specimens_s"]).replace([np.inf, -np.inf], np.nan)
        abm = a.groupby("point_id")["lrc"].mean().dropna()
        coh = s1["log_Rcount"].reindex(abm.index).dropna()
        common = abm.index.intersection(coh.index)
        abm_line = (f"\nAgent-based model, same {len(common)} points: median R_count {np.exp(abm[common].median()):.3f} "
                    f"vs cohort {np.exp(coh[common].median()):.3f}; Pearson r (log) = {np.corrcoef(abm[common], coh[common])[0, 1]:.2f}\n")

    TABLES.mkdir(parents=True, exist_ok=True)
    out.to_csv(TABLES / "abundance.csv")
    text = (out.to_markdown(floatfmt=".3f")
            + f"\n\nS1: share of the median raw-count effect (log scale) due to more deaths: {share_from_deaths:.0%}\n" + abm_line)
    (TABLES / "abundance.md").write_text(text)
    with pd.option_context("display.width", 220, "display.max_columns", 20, "display.float_format", "{:.3f}".format):
        print(out)
    print(text.split("\n\n", 1)[1])


if __name__ == "__main__":
    main()
