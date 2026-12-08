"""Supplementary tables for the manuscript -> paper/supplement_tables.md.

    uv run python scripts/paper_tables.py

Supplementary Table 1  parameter ranges and sources (config/params.yaml)
Supplementary Table 2  verdict under satiation (sigma) ranges (results/tables/sigma_constrained.csv)
Supplementary Table 3  agent-based check of the shared-site-fate ablations (results/tables/abm_shared.md)
"""

from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "results" / "tables"


def _rng(spec) -> tuple[str, str]:
    if not isinstance(spec, dict) or "dist" not in spec:
        return "fixed", str(spec)
    d = spec["dist"]
    if d in ("uniform", "loguniform"):
        return d, f"{spec['low']:g}–{spec['high']:g}"
    if d == "choice":
        return d, ", ".join(map(str, spec.get("options", spec.get("values", []))))
    return d, str(spec.get("value", ""))


def table_s1() -> str:
    p = yaml.safe_load((ROOT / "config" / "params.yaml").read_text())
    rows = []

    def walk(node, prefix):
        for k, v in node.items():
            name = f"{prefix}.{k}" if prefix else k
            if isinstance(v, dict) and "dist" in v:
                d, r = _rng(v)
                rows.append((name, d, r, v.get("source", "")))
            elif isinstance(v, dict):
                src = v.get("source")
                sub = {kk: vv for kk, vv in v.items() if kk != "source"}
                start = len(rows)
                walk(sub, name)
                if src and len(rows) > start:  # group-level source (stressors): attach to first row
                    n, d, r, s = rows[start]
                    rows[start] = (n, d, r, s or src)
            elif k != "source":
                rows.append((name, "fixed", str(v), ""))

    walk(p, "")
    lines = ["| Parameter | Distribution | Range | Source or reasoning |", "|---|---|---|---|"]
    for n, d, r, s in rows:
        lines.append(f"| `{n}` | {d} | {r} | {s.replace('|', '/')} |")
    return "\n".join(lines)


def table_s2() -> str:
    d = pd.read_csv(TABLES / "sigma_constrained.csv")
    out = pd.DataFrame({
        "σ range": d["range"], "Points": d["points"],
        "Median R (95% CI)": [f"{m:.3f} ({lo:.3f}–{hi:.3f})" for m, lo, hi in zip(d["median_R"], d["ci_low"], d["ci_high"])],
        "R > 1.1": (d["share_R_gt_1.1"] * 100).round().astype(int).astype(str) + "%",
        "R < 1": (d["share_R_lt_1"] * 100).round().astype(int).astype(str) + "%",
        "Weakest ablation": d["weakest_ablation"], "Verdict": d["verdict"]})
    return out.to_markdown(index=False)


def main() -> None:
    s3 = (TABLES / "abm_shared.md").read_text().split("\n", 2)[2].strip()
    text = f"""# Supplementary tables

## Supplementary Table 1. Parameter ranges and sources

All inputs are sampled independently by Latin hypercube. "ASSUMPTION" marks ranges with no direct empirical anchor, with the reasoning given. Scenario overrides are in `config/scenarios.yaml`.

{table_s1()}

## Supplementary Table 2. Verdict under alternative ranges of scavenger satiation σ

Subsets of the full sweep (σ was sampled uniformly and independently, so each subset is an exact sample of the narrower range). The weakest ablation is the one that keeps the least of the median effect.

{table_s2()}

## Supplementary Table 3. Agent-based check of the shared-site-fate ablations (ρ = 1, 200 points, 10 replicates)

"Kept" is the ablated median log R over the full model's on the same points; pearson_r compares the two models point by point (log R).

{s3}
"""
    out = ROOT / "paper" / "supplement_tables.md"
    out.write_text(text)
    print("wrote", out)


if __name__ == "__main__":
    main()
