"""Side-by-side v1 (placeholder ranges) vs v2 (literature ranges) headline tables.

    uv run python scripts/compare_versions.py
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
V1, V2 = ROOT / "archive/v1/results/tables", ROOT / "results/tables"


def main() -> None:
    cols = ["median_R", "share_R_gt_1.1", "share_R_lt_1"]
    d1 = pd.read_csv(V1 / "descriptive.csv", index_col=0)[cols].add_prefix("v1_")
    d2 = pd.read_csv(V2 / "descriptive.csv", index_col=0)[cols].add_prefix("v2_")
    desc = d1.join(d2, how="outer")
    a1 = pd.read_csv(V1 / "ablations.csv", index_col=0)[["effect_kept"]].add_prefix("v1_")
    a2 = pd.read_csv(V2 / "ablations.csv", index_col=0)[["effect_kept"]].add_prefix("v2_")
    abl = a1.join(a2, how="outer")
    s1 = pd.read_csv(V1 / "sobol.csv", index_col=0)["ST"].rename("v1_ST")
    s2 = pd.read_csv(V2 / "sobol.csv", index_col=0)["ST"].rename("v2_ST")
    sob = pd.concat([s1, s2], axis=1).sort_values("v2_ST", ascending=False).head(12)
    for name, df in (("descriptive", desc), ("ablations", abl), ("sobol_top12", sob)):
        df.to_markdown(V2 / f"v1_vs_v2_{name}.md", floatfmt=".3f")
        print(f"\n=== {name} ===\n{df.round(3).to_string()}")


if __name__ == "__main__":
    main()
