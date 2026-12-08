"""All report figures -> figures/*.png and *.svg. Reads the saved sweep and results/tables.

    uv run python scripts/make_figures.py

F1 model schematic             F6 satiation x discovery heatmap
F2 log R by scenario           F7 regime map (satiation x predation share)
F3 ablation forest plot        F8 example run (populations, predators, deaths by cause)
F4 Sobol indices               F9 robustness: R vs detectability beta
F5 group size x catastrophes heatmap
"""

import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.text  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

sys.path.insert(0, str(Path(__file__).parent))
from analyze import RESULTS, SCENARIOS, TABLES, point_table  # noqa: E402
from verdict import THRESH  # noqa: E402

FIG = Path(__file__).resolve().parents[1] / "figures"

# Reference palette (dataviz skill): categorical slots in fixed order, recessive inks.
BLUE, ORANGE = "#257de0", "#f47230"  # slot 1 = gregarious, slot 2 = solitary (validated pair)
INK, INK2, GRID = "#191919", "#666666", "#e4e4e4"
# Diverging blue <-> orange with a neutral gray midpoint at R = 1 (log R = 0). Not blue <-> red:
# Paleobiology's figure guide asks authors to avoid red/blue, red/green, blue/green and blue/yellow.
DIVERGING = LinearSegmentedColormap.from_list(
    "r_div", ["#0f4a96", "#519ced", "#efefef", "#f7a26a", "#b8470f"])
# Sequential single hue (blue, light -> dark) for shares.
SEQUENTIAL = LinearSegmentedColormap.from_list("seq", ["#cce3fd", "#6aabf1", "#2370cd", "#0e3d7e"])

LABELS = {
    "S0_null": "S0 null (both solitary)",
    "S1_full": "S1 full model",
    "S2a_no_catastrophes": "S2a no catastrophes",
    "S2b_no_satiation": "S2b no scavenger satiation",
    "S2c_no_discovery_bonus": "S2c no bonebed discovery bonus",
    "S2d_no_predation_effects": "S2d no group effect on predation",
    "S2e_all_off": "S2e all mechanisms off",
    "S3_adversarial": "S3 adversarial",
    "R1_beta_protective": "R1 groups only protect (β ≤ 1)",
}


def style() -> None:
    plt.rcParams.update({
        "font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK, "text.color": INK,
        "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
        "axes.titleweight": "bold", "axes.titlesize": 11, "axes.titlelocation": "left",
        "figure.dpi": 150, "savefig.bbox": "tight", "svg.fonttype": "none", "pdf.fonttype": 42,
    })


# Manuscript numbering (paper/manuscript.md). Journal copies drop the in-figure title (the caption
# carries it) and are written at 300 dpi to paper/figures/.
PAPER = {"F1_schematic": "Fig1", "F2_logR_by_scenario": "Fig2", "F3_ablation_forest": "Fig3",
         "F10_abm_crosscheck": "Fig4", "F11_counting_unit": "Fig5", "F12_mechanisms_shared": "Fig6",
         "F4_sobol": "SupplementaryFigure1", "F7_regime_map": "SupplementaryFigure2", "F5_groupsize_catastrophes": "SupplementaryFigure3",
         "F6_satiation_discovery": "SupplementaryFigure4", "F9_beta_robustness": "SupplementaryFigure5", "F8_example_run": "SupplementaryFigure6"}
PAPER_DIR = FIG.parent / "paper" / "figures"
# Paleobiology figure guide: printed at most two columns (18 cm) wide; text sans serif, not bold,
# and at least 8 pt at final size.
PRINT_WIDTH_IN, MIN_PT = 18 / 2.54, 8.0


def _journal_text(fig) -> None:
    """Enlarge any text that would print below MIN_PT at two-column width, and unbold it."""
    fig.canvas.draw()
    width = fig.get_tightbbox().width  # inches, as saved with bbox="tight"
    scale = min(1.0, PRINT_WIDTH_IN / width)
    for txt in fig.findobj(matplotlib.text.Text):
        if not txt.get_text():
            continue
        txt.set_fontweight("normal")
        if txt.get_fontsize() * scale < MIN_PT:
            txt.set_fontsize(MIN_PT / scale)


def save(fig, name: str) -> None:
    for ext in ("png", "svg"):
        fig.savefig(FIG / f"{name}.{ext}")
    if name in PAPER:
        PAPER_DIR.mkdir(parents=True, exist_ok=True)
        for ax in fig.axes:  # drop only the "Fn." figure titles; keep panel titles
            for loc in ("left", "center", "right"):
                if re.match(r"F\d+\.", ax.get_title(loc=loc)):
                    ax.set_title("", loc=loc)
        if fig._suptitle is not None and re.match(r"F\d+\.", fig._suptitle.get_text()):
            fig._suptitle.set_text("")
        _journal_text(fig)
        for ext, kw in (("png", {"dpi": 300}), ("pdf", {})):
            fig.savefig(PAPER_DIR / f"{PAPER[name]}.{ext}", **kw)
    plt.close(fig)
    print("wrote", name)


def f1_schematic() -> None:
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.set_axis_off()
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)

    def box(x, y, w, h, title, body):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                    fc="#f6f6f6", ec=INK2, lw=1))
        ax.text(x + 0.15, y + h - 0.25, title, weight="bold", va="top")
        ax.text(x + 0.15, y + h - 0.62, body, va="top", color=INK2, fontsize=8.5, linespacing=1.4)

    def arrow(a, b, label=""):
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=12, color=INK2, lw=1.2))
        if label:
            ax.text((a[0] + b[0]) / 2 + 0.05, (a[1] + b[1]) / 2 + 0.05, label, ha="left", fontsize=8, color=INK2)

    box(0.1, 2.9, 3.0, 1.9, "Model C: stressors", "floods, droughts, ash, disease\nhit whole groups at once\nequal expected deaths;\nonly clustering differs")
    box(0.1, 0.2, 3.0, 2.2, "Model B: predation", "per-capita hazard\na·P·g^(β−1)·v(g)\npredator numbers respond\nto kills (calibrated)")
    box(3.9, 1.2, 2.4, 2.6, "Population loop", "200 years, yearly steps\ngregarious twin (group g)\nvs solitary twin (g = 1)\nshared catastrophe draws")
    box(7.3, 1.2, 2.65, 2.6, "Model A: taphonomy", "burial vs scavenging race\nper death cluster\nsatiation σ, discovery γ\n→ expected specimens")
    arrow((3.1, 3.8), (3.9, 3.1))
    arrow((3.1, 1.3), (3.9, 1.9))
    ax.text(3.2, 4.0, "mass deaths", fontsize=8, color=INK2)
    ax.text(3.2, 1.0, "kills", fontsize=8, color=INK2)
    arrow((6.3, 2.5), (7.3, 2.5))
    ax.text(6.8, 2.65, "death\nclusters", ha="center", fontsize=8, color=INK2)
    ax.text(8.62, 0.75, "R = fossils per death (gregarious)\n     ÷ fossils per death (solitary)", ha="center", fontsize=8.5)
    save(fig, "F1_schematic")


def f2_violin(pts: dict) -> None:
    order = [s for s in SCENARIOS if s in pts]
    fig, ax = plt.subplots(figsize=(7, 4.8))
    data = [pts[s]["log_R"].dropna().to_numpy() for s in order]
    parts = ax.violinplot(data, orientation="horizontal", showextrema=False, widths=0.8)
    for body in parts["bodies"]:
        body.set_facecolor(BLUE)
        body.set_alpha(0.35)
        body.set_edgecolor(BLUE)
    meds = [np.median(d) for d in data]
    ax.scatter(meds, range(1, len(order) + 1), color=INK, s=18, zorder=3)
    for i, m in enumerate(meds, 1):
        ax.text(1.01, i, f"median {np.exp(m):.2f}", va="center", fontsize=8.5, color=INK2,
                transform=ax.get_yaxis_transform())
    ax.axvline(0, color=INK2, lw=1)
    ax.set_yticks(range(1, len(order) + 1), [LABELS[s] for s in order])
    ax.invert_yaxis()
    ticks = [0.67, 0.8, 1, 1.25, 1.5, 2]
    ax.set_xticks(np.log(ticks), [str(t) for t in ticks])
    ax.set_xlim(np.log(0.6), 0.95)
    ax.set_xlabel("R, gregarious ÷ solitary fossils per death (log scale; 1 = no bias)")
    ax.set_title("F2. Representation ratio per parameter point, by scenario")
    save(fig, "F2_logR_by_scenario")


def f3_forest() -> None:
    abl = pd.read_csv(TABLES / "ablations.csv", index_col=0)
    fig, ax = plt.subplots(figsize=(8, 3.8))
    y = np.arange(len(abl))
    ax.errorbar(abl["mean_dlogR"], y, xerr=[abl["mean_dlogR"] - abl["ci_low"], abl["ci_high"] - abl["mean_dlogR"]],
                fmt="o", color=BLUE, ms=6, capsize=0, lw=2)
    for yi, (_, r) in zip(y, abl.iterrows()):
        ax.text(0.07, yi, f"{max(r['effect_kept'], 0):.0%} of S1 effect kept", va="center", fontsize=8.5, color=INK2)
    ax.axvline(0, color=INK2, lw=1)
    ax.set_yticks(y, [LABELS[s] for s in abl.index])
    ax.invert_yaxis()
    ax.set_xlim(-0.33, 0.25)
    ax.set_xlabel("Change in log R vs S1 on the same parameter points (mean, 95% CI)")
    ax.set_title("F3. What each mechanism contributes")
    save(fig, "F3_ablation_forest")


def f4_sobol() -> None:
    path = TABLES / "sobol.csv"
    if not path.exists():
        print("skip F4: run scripts/sobol.py analyze first")
        return
    full = pd.read_csv(path, index_col=0)
    floor = full.loc["species.body_mass_kg", "ST"]  # unused input: its ST is pure noise
    s = full.drop("species.body_mass_kg").sort_values("ST").tail(15)
    names = [n.split(".")[-1] if n.count(".") < 2 else ".".join(n.split(".")[-2:]) for n in s.index]
    names = [n.replace("cause_scavenging_multiplier.predation", "predator-kill scavenging ×")
             .replace("predation_share", "predation share").replace(".", " ").replace("_", " ") for n in names]
    fig, ax = plt.subplots(figsize=(8, 5.5))
    y = np.arange(len(s))
    ax.barh(y + 0.2, s["ST"], 0.38, xerr=s["ST_conf"], color=BLUE, label="total-order ST (incl. interactions)",
            error_kw={"lw": 0.8, "ecolor": INK2})
    ax.barh(y - 0.2, s["S1"].clip(lower=0), 0.38, xerr=s["S1_conf"], color=ORANGE, label="first-order S1 (alone)",
            error_kw={"lw": 0.8, "ecolor": INK2})
    ax.axvline(floor, color=INK2, lw=1, ls=":", label="noise floor (ST of an unused dummy input)")
    ax.set_yticks(y, names)
    ax.set_xlabel("Share of variance in log R")
    ax.legend(loc="lower right", frameon=False)
    ax.set_title("F4. Sobol sensitivity: which assumptions drive R (top 15)")
    save(fig, "F4_sobol")


def heat(ax, df, x, y, xbins, ybins, value="log_R", stat="median", cmap=DIVERGING, norm=None, fmt=None):
    xb, yb = pd.cut(df[x], xbins), pd.cut(df[y], ybins)
    grid = df.groupby([yb, xb], observed=False)[value].agg(stat).unstack()
    im = ax.imshow(grid.to_numpy(), origin="lower", aspect="auto", cmap=cmap, norm=norm,
                   extent=[0, len(xbins) - 1, 0, len(ybins) - 1])
    for i in range(grid.shape[0]):
        for j in range(grid.shape[1]):
            v = grid.iat[i, j]
            if np.isfinite(v):
                ax.text(j + 0.5, i + 0.5, fmt(v), ha="center", va="center", fontsize=7.5, color=INK)
    ax.grid(False)
    return im, grid


def f5_group_catastrophe(s1: pd.DataFrame) -> None:
    gb = np.geomspace(5, 500, 7)
    cb = np.quantile(s1["catastrophe_share_s"], np.linspace(0, 1, 7))
    fig, ax = plt.subplots(figsize=(7, 5))
    norm = TwoSlopeNorm(0, np.log(0.8), np.log(1.8))
    im, _ = heat(ax, s1, "species.group_size", "catastrophe_share_s", gb, cb, norm=norm,
                 fmt=lambda v: f"{np.exp(v):.2f}")
    ax.set_xticks(range(7), [f"{b:.0f}" for b in gb])
    ax.set_yticks(range(7), [f"{b:.0%}" for b in cb])
    ax.set_xlabel("Group size (bin edges)")
    ax.set_ylabel("Share of deaths from catastrophes\n(solitary twin, sextiles)")
    fig.colorbar(im, ax=ax, label="median R", ticks=np.log([0.8, 1, 1.25, 1.5, 1.8])).ax.set_yticklabels(
        ["0.8", "1", "1.25", "1.5", "1.8"])
    ax.set_title("F5. Bias grows with group size, most where catastrophes are common")
    save(fig, "F5_groupsize_catastrophes")


def f6_sigma_gamma(s1: pd.DataFrame) -> None:
    sb, gb = np.linspace(-0.3, 0.6, 7), np.linspace(0, 1, 6)
    fig, ax = plt.subplots(figsize=(7, 4.6))
    norm = TwoSlopeNorm(0, np.log(0.8), np.log(1.8))
    im, _ = heat(ax, s1, "taphonomy.satiation_sigma", "taphonomy.discovery_gamma", sb, gb, norm=norm,
                 fmt=lambda v: f"{np.exp(v):.2f}")
    ax.set_xticks(range(7), [f"{b:.2f}" for b in sb])
    ax.set_yticks(range(6), [f"{b:.1f}" for b in gb])
    ax.set_xlabel("Scavenger satiation σ  (< 0: clusters attract scavengers)")
    ax.set_ylabel("Discovery scaling γ")
    fig.colorbar(im, ax=ax, label="median R", ticks=np.log([0.8, 1, 1.25, 1.5, 1.8])).ax.set_yticklabels(
        ["0.8", "1", "1.25", "1.5", "1.8"])
    ax.set_title("F6. The two taphonomic assumptions")
    save(fig, "F6_satiation_discovery")


def f7_regime(s1: pd.DataFrame) -> None:
    sb, pb = np.linspace(-0.3, 0.6, 7), np.linspace(0.05, 0.4, 6)
    d = s1.assign(big=(s1["log_R"] > THRESH).astype(float))
    fig, ax = plt.subplots(figsize=(7, 4.6))
    im, _ = heat(ax, d, "taphonomy.satiation_sigma", "predation.predation_share", sb, pb, value="big", stat="mean",
                 cmap=SEQUENTIAL, norm=plt.Normalize(0, 1), fmt=lambda v: f"{v:.0%}")
    for t in ax.texts:
        if float(t.get_text().rstrip("%")) > 60:
            t.set_color("white")
    ax.set_xticks(range(7), [f"{b:.2f}" for b in sb])
    ax.set_yticks(range(6), [f"{b:.0%}" for b in pb])
    ax.set_xlabel("Scavenger satiation σ")
    ax.set_ylabel("Predation share of non-catastrophe\ndeaths (solitary)")
    fig.colorbar(im, ax=ax, label="share of points with R > 1.1")
    ax.set_title("F7. Regime map: where the bias clears R > 1.1")
    save(fig, "F7_regime_map")


def f8_example() -> None:
    from dinosim.causes import CAUSE_NAMES
    from dinosim.pipeline import build_models
    from dinosim.population import simulate_pair
    from dinosim.sampling import scenario_points

    pts = scenario_points("S1_full", n_points=200)
    row = pts.iloc[(pts["species.group_size"] - 40).abs().idxmin()].to_dict()  # a mid-sized herd
    m = build_models(row)
    greg, sol = simulate_pair(m["group_size"], m["population"], m["predation"], m["stressors"],
                              np.random.default_rng(7))
    years = np.arange(len(greg.population))
    fig, axes = plt.subplots(3, 1, figsize=(6.8, 8.4))
    for ax, attr, title in ((axes[0], "population", "A  Prey population"), (axes[1], "predators", "B  Predators")):
        ends = []
        for rec, c, name in ((greg, BLUE, f"gregarious (g = {m['group_size']})"), (sol, ORANGE, "solitary")):
            series = getattr(rec, attr)
            ax.plot(years, series, color=c, lw=2)
            ends.append([series[-10:].mean(), name])
        lo, hi = ax.get_ylim()
        gap = 0.08 * (hi - lo)  # keep the two end labels apart
        if abs(ends[0][0] - ends[1][0]) < gap:
            mid = (ends[0][0] + ends[1][0]) / 2
            top, bottom = sorted(ends, key=lambda e: -e[0])
            top[0], bottom[0] = mid + gap / 2, mid - gap / 2
        for yv, name in ends:
            ax.text(years[-1] + 3, yv, name, color=INK, fontsize=8, va="center")
        ax.axvspan(0, m["population"].burn_in_years, color=GRID, alpha=0.6, lw=0)
        ax.set_xlim(0, years[-1] + 70)
        ax.set_title(title)
        ax.set_xlabel("year (grey = burn-in, not recorded)")
    ax = axes[2]
    x = np.arange(len(CAUSE_NAMES))
    for off, rec, c, name in ((-0.2, greg, BLUE, "gregarious"), (0.2, sol, ORANGE, "solitary")):
        ax.bar(x + off, rec.deaths_by_cause / rec.deaths, 0.38, color=c, label=name)
    ax.set_xticks(x, CAUSE_NAMES, rotation=30)
    ax.set_title("C  Deaths by cause")
    ax.set_ylabel("share of recorded deaths")
    ax.legend(frameon=False)
    fig.suptitle("F8. One paired run (S1 parameter point, seed 7)", x=0.01, ha="left", weight="bold")
    fig.tight_layout()
    save(fig, "F8_example_run")


def f9_beta(r1: pd.DataFrame) -> None:
    bins = np.linspace(0, 1.5, 11)
    b = pd.cut(r1["predation.detectability_beta"], bins)
    g = r1.groupby(b, observed=False)["log_R"]
    mids = (bins[:-1] + bins[1:]) / 2
    q = g.quantile([0.25, 0.5, 0.75]).unstack()
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.fill_between(mids, np.exp(q[0.25]), np.exp(q[0.75]), color=BLUE, alpha=0.2, lw=0)
    ax.plot(mids, np.exp(q[0.5]), color=BLUE, lw=2, marker="o", ms=5)
    ax.text(mids[1], np.exp(q[0.25].iloc[1]) - 0.012, "middle 50% of points", color=INK2, fontsize=8.5, va="top")
    ax.text(mids[1], np.exp(q[0.5].iloc[1]) + 0.008, "median", color=INK, fontsize=8.5, va="bottom")
    ax.axhline(1, color=INK2, lw=1)
    ax.axvline(1, color=INK2, lw=1, ls=":")
    ax.text(1.02, ax.get_ylim()[1] * 0.98, "β > 1: groups attract predators\nmore than proportionally",
            fontsize=8.5, color=INK2, va="top")
    ax.set_xlabel("Detectability exponent β")
    ax.set_ylabel("R (gregarious ÷ solitary)")
    ax.set_title("F9. The bias shrinks as herds attract predators")
    save(fig, "F9_beta_robustness")


def f10_abm() -> None:
    path = TABLES / "abm_crosscheck_points.csv"
    if not path.exists():
        return
    d = pd.read_csv(path).dropna()
    x, y = np.exp(d["cohort"]), np.exp(d["abm"])
    fig, ax = plt.subplots(figsize=(5.6, 5.2))
    lo, hi = 0.6, max(x.max(), y.max()) * 1.05
    ax.plot([lo, hi], [lo, hi], color=INK2, lw=1, ls=":")
    ax.axhline(1, color=GRID, lw=1, zorder=0)
    ax.axvline(1, color=GRID, lw=1, zorder=0)
    ax.scatter(x, y, s=22, color=BLUE, edgecolor="white", linewidth=0.8, zorder=3)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ticks = [t for t in (0.67, 1, 1.5, 2, 3, 5, 8) if t <= hi]
    for axis in (ax.xaxis, ax.yaxis):
        axis.set_major_locator(plt.FixedLocator(ticks))
        axis.set_major_formatter(plt.FixedFormatter([f"{t:g}" for t in ticks]))
        axis.set_minor_locator(plt.NullLocator())
    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    r = np.corrcoef(d["cohort"], d["abm"])[0, 1]
    ax.text(0.04, 0.96, f"200 parameter points, 10 replicates each\nPearson r (log R) = {r:.2f}\ndotted line: perfect agreement",
            transform=ax.transAxes, va="top", fontsize=8.5, color=INK2)
    ax.set_xlabel("R, cohort model")
    ax.set_ylabel("R, agent-based model")
    ax.set_title("F10. Independent agent-based model reproduces R")
    save(fig, "F10_abm_crosscheck")


def f11_counting_unit() -> None:
    path = TABLES / "preservation_corr.csv"
    if not path.exists():
        return
    d = pd.read_csv(path)
    d = d[d["sigma"] == "all sigma"]
    fig, ax = plt.subplots(figsize=(6.2, 4.2))
    for metric, color, label in (("specimens per death", BLUE, "specimens per death"),
                                 ("sites per death", ORANGE, "fossil sites per death (occurrences)")):
        m = d[d["metric"] == metric].sort_values("rho")
        ax.plot(m["rho"], m["median"], color=color, lw=2, marker="o", ms=7, label=label)
        ax.fill_between(m["rho"], m["ci_low"], m["ci_high"], color=color, alpha=0.15, lw=0)
        last = m.iloc[-1]
        ax.text(last["rho"] + 0.03, last["median"], f"{last['median']:.2f}", va="center", fontsize=9, color=INK)
    ax.axhline(1, color=INK2, lw=1)
    ax.set_xticks([0, 0.5, 1], ["0\nindependent", "0.5", "1\nall or nothing"])
    ax.set_xlim(-0.05, 1.15)
    ax.set_yscale("log")
    ax.yaxis.set_major_locator(plt.FixedLocator([0.8, 0.9, 1, 1.25, 1.5, 2]))
    ax.yaxis.set_major_formatter(plt.FixedFormatter(["0.8", "0.9", "1", "1.25", "1.5", "2"]))
    ax.yaxis.set_minor_locator(plt.NullLocator())
    ax.set_ylim(0.8, 2.2)
    ax.set_xlabel("Shared fate of carcasses buried at one site (ρ)")
    ax.set_ylabel("Gregarious ÷ solitary (median)")
    ax.legend(loc="upper left", frameon=False)
    ax.set_title("F11. Bonebeds as units: more specimens, fewer sites")
    save(fig, "F11_counting_unit")


def _kept(base: Path, full: str, ablated: str, ids=None) -> float:
    """Median log R of an ablation over the full model's, on the same points."""
    def pts(name):
        d = pd.read_parquet(base / name, columns=["point_id", "error", "log_R"])
        s = d[d["error"].isna()].groupby("point_id")["log_R"].mean().dropna()
        return s if ids is None else s.reindex(ids).dropna()
    f, a = pts(full), pts(ablated)
    c = f.index.intersection(a.index)
    return a[c].median() / f[c].median()


def f12_mechanisms_shared() -> None:
    """Effect kept under each ablation, independent (rho 0) vs all-or-nothing sites (rho 1)."""
    need = [RESULTS / "P2_rho1_S2a_no_catastrophes", RESULTS / "abm" / "P2_rho1_S2a_no_catastrophes"]
    if not all(n.exists() for n in need):
        return
    abl = [("No catastrophes", "S2a_no_catastrophes", "P2_rho1_S2a_no_catastrophes"),
           ("No discovery bonus", "S2c_no_discovery_bonus", "S2c_no_discovery_bonus"),
           ("No scavenger satiation", "S2b_no_satiation", "P2_rho1_S2b_no_satiation"),
           ("No group effect on predation", "S2d_no_predation_effects", "P2_rho1_S2d_no_predation_effects")]
    abm = RESULTS / "abm"
    fig, ax = plt.subplots(figsize=(6.6, 3.4))
    y = np.arange(len(abl))
    for dy, color, label, full, col, abm_full in ((-0.12, BLUE, "independent preservation (ρ = 0)", "S1_full", 1, "S1_full"),
                                                    (0.12, ORANGE, "all-or-nothing sites (ρ = 1)", "P1_rho1", 2, "P1_rho1")):
        coh = [_kept(RESULTS, full, a[col]) for a in abl]
        ax.scatter(coh, y + dy, s=64, color=color, edgecolor="white", linewidth=1.5, zorder=3, label=label + ", cohort")
        ab = [(_kept(abm, abm_full, a[col]) if (abm / a[col]).exists() else np.nan) for a in abl]
        ax.scatter(ab, y + dy, s=64, facecolor="none", edgecolor=color, linewidth=1.6, zorder=4, label=label + ", agent-based")
        for yi, v, w in zip(y, coh, ab):
            x = np.nanmax([v, w]) + 0.03
            if v < 0.5 < x + 0.06:  # would hit the threshold line: label just above the marker instead
                ax.text(v, yi + dy - 0.13, f"{v:.0%}", ha="center", va="bottom", fontsize=8, color=INK)
            else:
                ax.text(x, yi + dy, f"{v:.0%}", va="center", fontsize=8, color=INK)
    ax.axvline(0.5, color=INK2, lw=1, ls="--")
    ax.text(0.51, -0.55, "50% threshold", fontsize=8, color=INK2, va="bottom")
    ax.set_ylim(len(abl) - 0.55, -0.7)
    ax.set_yticks(y, [a[0] for a in abl])
    ax.set_xlim(0, 1.08)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
    ax.set_xlabel("Share of the median effect kept when the mechanism is switched off")
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.22), ncol=2, frameon=False, fontsize=8)
    ax.set_title("F12. Under shared site fate the bias rests on mass death")
    save(fig, "F12_mechanisms_shared")


def main() -> None:
    FIG.mkdir(exist_ok=True)
    style()
    pts = {s: point_table(pd.read_parquet(RESULTS / s)) for s in SCENARIOS if (RESULTS / s).exists()}
    f1_schematic()
    f2_violin(pts)
    f3_forest()
    f4_sobol()
    f5_group_catastrophe(pts["S1_full"])
    f6_sigma_gamma(pts["S1_full"])
    f7_regime(pts["S1_full"])
    f8_example()
    f9_beta(pts["S1_full"])  # v2: S1 itself spans beta 0–1.5
    f10_abm()
    f11_counting_unit()
    f12_mechanisms_shared()


if __name__ == "__main__":
    main()
