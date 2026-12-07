"""Phase 8 statistics from the saved sweep (no reruns). Writes results/tables/*.csv and .md.

    uv run python scripts/analyze.py

1. Descriptive summary of point-level log R per scenario
2. Effect sizes for S1: median log R (cluster bootstrap), paired Cohen's d, detection ratio
3. OLS regression of point log R on standardized parameters, HC3 errors
4. Spearman correlations of parameters with log R
5. Regime map: shallow decision tree for "R > 1.1" vs not
6. Ablation table (paired against S1 on the same points)
Sobol indices live in scripts/sobol.py.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy.stats import spearmanr
from sklearn.tree import DecisionTreeClassifier, export_text

sys.path.insert(0, str(Path(__file__).parent))
from verdict import ABLATIONS, THRESH, boot_ci  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
TABLES = RESULTS / "tables"
SCENARIOS = ["S0_null", "S1_full", *ABLATIONS, "S3_adversarial", "R1_beta_protective"]

# Parameters that vary in S1 and enter at least one model (body mass is sampled but unused).
PARAMS = {
    "log_group_size": "species.group_size",
    "satiation_sigma": "taphonomy.satiation_sigma",
    "discovery_gamma": "taphonomy.discovery_gamma",
    "beta": "predation.detectability_beta",
    "kappa": "predation.vigilance_kappa",
    "p_multi_kill": "predation.p_multi_kill",
    "predation_share": "predation.predation_share",
    "predator_specialization": "predation.predator_specialization",
    "pred_scav_mult": "taphonomy.cause_scavenging_multiplier.predation",
    "log_scavenging_rate": "taphonomy.scavenging_rate",
    "log_flood_rate": "stressors.flood.rate",
    "log_drought_rate": "stressors.drought.rate",
    "log_disease_rate": "stressors.disease.rate",
    "log_ash_rate": "stressors.ash.rate",
    "log_flood_burial": "taphonomy.cause_burial_multiplier.flood",
    "background_mortality": "species.background_mortality",
    "log_population": "species.equilibrium_population",
    "log_discovery_prob": "taphonomy.discovery_prob",
}


def point_table(df: pd.DataFrame) -> pd.DataFrame:
    """One row per parameter point: inputs + replicate-averaged outcomes."""
    ok = df[df["error"].isna()].copy()
    with np.errstate(divide="ignore", invalid="ignore"):  # zero-yield runs -> NaN, as for R
        for t in "gs":
            rate = ok[f"expected_specimens_{t}"] / ok[f"deaths_{t}"]
            ok[f"log_rate_{t}"] = np.log(rate.where(rate > 0))
    inputs = [c for c in ok.columns if c.startswith(("species.", "predation.", "stressors.", "taphonomy."))]
    agg = {c: (c, "first") for c in inputs}
    for c in ("log_R", "log_rate_g", "log_rate_s", "detected_g", "detected_s",
              "predation_share_g", "predation_share_s", "catastrophe_share_g", "catastrophe_share_s",
              "mean_cluster_g", "mean_cluster_s", "extinct_g", "extinct_s"):
        agg[c] = (c, "mean")
    pts = ok.groupby("point_id").agg(**agg)
    for short, col in PARAMS.items():
        pts[short] = np.log(pts[col]) if short.startswith("log_") else pts[col]
    pts["habitat"] = pts["taphonomy.habitat"]
    return pts


def md(df: pd.DataFrame, path: Path, floatfmt: str = ".3f") -> None:
    df.to_csv(path.with_suffix(".csv"))
    path.with_suffix(".md").write_text(df.to_markdown(floatfmt=floatfmt) + "\n")


def main() -> None:
    TABLES.mkdir(parents=True, exist_ok=True)
    pts = {s: point_table(pd.read_parquet(RESULTS / s)) for s in SCENARIOS if (RESULTS / s).exists()}
    s1 = pts["S1_full"]

    # 1. Descriptive
    rows = []
    for name, p in pts.items():
        lr = p["log_R"]
        lo, hi = boot_ci(lr.to_numpy())
        rows.append({"scenario": name, "points": len(p), "median_R": np.exp(lr.median()),
                     "ci_low": np.exp(lo), "ci_high": np.exp(hi),
                     "iqr_low": np.exp(lr.quantile(0.25)), "iqr_high": np.exp(lr.quantile(0.75)),
                     "share_R_gt_1": (lr > 0).mean(), "share_R_gt_1.1": (lr > THRESH).mean(),
                     "share_R_lt_1": (lr < 0).mean()})
    desc = pd.DataFrame(rows).set_index("scenario")
    md(desc, TABLES / "descriptive")
    print("=== 1. Point-level R by scenario ===\n", desc.round(3).to_string())

    # 2. Effect sizes (S1)
    diff = s1["log_rate_g"] - s1["log_rate_s"]
    eff = pd.Series({
        "median_R": np.exp(s1["log_R"].median()),
        "mean_R_geometric": np.exp(s1["log_R"].mean()),
        "cohens_d_paired_log_rate": diff.mean() / diff.std(),
        "detection_prob_gregarious": s1["detected_g"].mean(),
        "detection_prob_solitary": s1["detected_s"].mean(),
        "detection_ratio": s1["detected_g"].mean() / s1["detected_s"].mean(),
        "predation_share_of_deaths_g": s1["predation_share_g"].mean(),
        "predation_share_of_deaths_s": s1["predation_share_s"].mean(),
        "catastrophe_share_of_deaths_g": s1["catastrophe_share_g"].mean(),
        "catastrophe_share_of_deaths_s": s1["catastrophe_share_s"].mean(),
        "extinction_rate_g": s1["extinct_g"].mean(),
        "extinction_rate_s": s1["extinct_s"].mean(),
    }, name="S1_full")
    md(eff.to_frame(), TABLES / "effect_sizes")
    print("\n=== 2. Effect sizes (S1) ===\n", eff.round(3).to_string())

    # 3. Regression (standardized predictors, HC3)
    z = s1[list(PARAMS)].apply(lambda c: (c - c.mean()) / c.std())
    z["log_R"] = s1["log_R"]
    z["habitat"] = s1["habitat"]
    formula = ("log_R ~ " + " + ".join(PARAMS) + " + C(habitat, Treatment('floodplain'))"
               " + log_group_size:satiation_sigma + log_group_size:predation_share"
               " + log_group_size:beta + predation_share:pred_scav_mult")
    fit = smf.ols(formula, data=z).fit(cov_type="HC3")
    coefs = pd.DataFrame({"coef": fit.params, "ci_low": fit.conf_int()[0], "ci_high": fit.conf_int()[1],
                          "p": fit.pvalues}).drop("Intercept")
    coefs = coefs.reindex(coefs["coef"].abs().sort_values(ascending=False).index)
    md(coefs, TABLES / "regression", floatfmt=".4f")
    print(f"\n=== 3. OLS on point log R (standardized; HC3). R² = {fit.rsquared:.3f}, n = {int(fit.nobs):,} ===")
    print(coefs.round(4).to_string())

    # 4. Spearman
    sp = pd.Series({k: spearmanr(s1[k], s1["log_R"]).statistic for k in PARAMS}, name="spearman_rho")
    sp = sp.reindex(sp.abs().sort_values(ascending=False).index)
    md(sp.to_frame(), TABLES / "spearman")
    print("\n=== 4. Spearman rho with log R ===\n", sp.round(3).to_string())

    # 5. Regime map
    X = s1[list(PARAMS)].assign(**{f"habitat_{h}": (s1["habitat"] == h).astype(int) for h in ("upland", "coastal")})
    y = s1["log_R"] > THRESH
    tree = DecisionTreeClassifier(max_depth=3, min_samples_leaf=500, random_state=0).fit(X, y)
    rules = export_text(tree, feature_names=list(X.columns), show_weights=True)
    (TABLES / "regime_tree.txt").write_text(rules)
    print(f"\n=== 5. Regime tree: R > 1.1 (base rate {y.mean():.1%}, tree accuracy {tree.score(X, y):.1%}) ===\n{rules}")

    # 6. Ablations
    rows = []
    for name in [*ABLATIONS, "S3_adversarial", "R1_beta_protective"]:
        if name not in pts:
            continue
        a = pts[name]["log_R"]
        common = a.index.intersection(s1.index)
        d = (a[common] - s1.loc[common, "log_R"]).to_numpy()
        lo, hi = boot_ci(d, stat=np.mean)
        rows.append({"scenario": name, "median_R": np.exp(a.median()), "mean_dlogR": d.mean(),
                     "ci_low": lo, "ci_high": hi,
                     "effect_kept": a[common].median() / s1.loc[common, "log_R"].median()})
    abl = pd.DataFrame(rows).set_index("scenario")
    md(abl, TABLES / "ablations")
    print("\n=== 6. Paired change vs S1 ===\n", abl.round(3).to_string())


if __name__ == "__main__":
    main()
