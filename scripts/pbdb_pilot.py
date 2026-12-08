"""Feasibility pilot: can PBDB occurrence data test the counting-unit prediction?

Data: Paleobiology Database occurrences (CC BY 4.0), downloaded 2026-12-07 to
data/raw/pbdb/occs_lateK_NA.csv (not in git) with:

  https://paleobiodb.org/data1.2/occs/list.csv?base_name=Dinosauria&exclude_id=txn:36616
    &strat=Dinosaur Park,Hell Creek,Horseshoe Canyon,Two Medicine,Kaiparowits
    &show=coll,abund,strat,ident,class,loc

Model prediction: specimens per discovered site, gregarious / solitary = R / R_occ. Deaths cancel,
so it can be compared with data that have no death counts. ~1.0 with independent preservation,
2-4 with shared site fate.

Classes (provisional, from published bonebed records, not from these counts):
  bonebed clade     Hadrosauridae; centrosaurine ceratopsids
  no-bonebed clade  Ankylosauridae, Nodosauridae, Pachycephalosauridae, Thescelosauridae, Leptoceratopsidae
  excluded          theropods (predators; mostly teeth from microsites), chasmosaurines (contested)

    uv run python scripts/pbdb_pilot.py     # -> results/tables/pbdb_pilot.md
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from preservation_corr import point_metrics  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "pbdb" / "occs_lateK_NA.csv"
RESULTS = ROOT / "results"
CENTRO = {"Centrosaurus", "Styracosaurus", "Einiosaurus", "Achelousaurus", "Pachyrhinosaurus", "Coronosaurus", "Wendiceratops"}
NO_BB = {"Ankylosauridae", "Nodosauridae", "Pachycephalosauridae", "Thescelosauridae", "Leptoceratopsidae"}


def model_prediction() -> pd.DataFrame:
    rows = []
    for sc, rho in (("P1_rho0", 0.0), ("P1_rho05", 0.5), ("P1_rho1", 1.0)):
        pm = point_metrics(RESULTS / sc)
        prm = pd.read_parquet(RESULTS / sc, columns=["point_id", "taphonomy.satiation_sigma", "taphonomy.discovery_gamma"]) \
            .groupby("point_id").first().reindex(pm.index)
        sps = (pm["R"] - pm["R_occ"]).dropna()
        ev = (prm["taphonomy.discovery_gamma"].between(0.5, 1) & prm["taphonomy.satiation_sigma"].between(0, 0.4)).reindex(sps.index)
        for name, s in (("all ranges", sps), ("evidence-based", sps[ev])):
            q = np.exp(s.quantile([0.25, 0.5, 0.75]))
            rows.append({"rho": rho, "ranges": name, "median": q[0.5], "q25": q[0.25], "q75": q[0.75]})
    return pd.DataFrame(rows)


def classify(d: pd.DataFrame) -> pd.Series:
    bb = (d["family"] == "Hadrosauridae") | d["genus"].isin(CENTRO)
    no = d["family"].isin(NO_BB)
    return pd.Series(np.select([bb, no], ["bonebed clade", "no-bonebed clade"], None), index=d.index)


def data_summary(d: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    cov = pd.DataFrame({
        "occurrences": d.groupby("formation").size(),
        "collections": d.groupby("formation")["collection_no"].nunique(),
        "with_abundance": d.groupby("formation")["abund_value"].apply(lambda s: s.notna().mean()),
    })
    d = d.assign(cls=classify(d)).dropna(subset=["cls"])
    out = []
    for unit in ("specimens", "individuals"):
        u = d[d["abund_unit"] == unit]
        per_loc = u.groupby(["formation", "cls", "collection_no"])["abund_value"].sum().reset_index()
        for (fm, c), g in list(per_loc.groupby(["formation", "cls"])) + [(("all five", c), g) for c, g in per_loc.groupby("cls")]:
            out.append({"unit": unit, "formation": fm, "class": c, "localities": len(g), "total": g["abund_value"].sum(),
                        "mean_per_locality": g["abund_value"].mean(), "median_per_locality": g["abund_value"].median(),
                        "max": g["abund_value"].max()})
    t = pd.DataFrame(out)
    ratio = t.pivot_table(index=["unit", "formation"], columns="class", values="mean_per_locality")
    ratio["bonebed ÷ no-bonebed"] = ratio["bonebed clade"] / ratio["no-bonebed clade"]
    return cov, t, ratio


def main() -> None:
    d = pd.read_csv(RAW, low_memory=False)
    units = d["abund_unit"].value_counts(dropna=False).rename_axis("abund_unit").reset_index()
    cov, t, ratio = data_summary(d)
    pred = model_prediction()
    text = ("## Model prediction: specimens per discovered site, gregarious ÷ solitary\n\n" + pred.to_markdown(index=False, floatfmt=".2f")
            + "\n\n## PBDB coverage by formation\n\n" + cov.to_markdown(floatfmt=".2f")
            + "\n\n## Abundance units (all occurrences)\n\n" + units.to_markdown(index=False)
            + "\n\n## Per-locality abundance by class\n\n" + t.to_markdown(index=False, floatfmt=".2f")
            + "\n\n## Mean per locality, bonebed ÷ no-bonebed clade\n\n" + ratio.to_markdown(floatfmt=".2f") + "\n")
    (RESULTS / "tables").mkdir(parents=True, exist_ok=True)
    (RESULTS / "tables" / "pbdb_pilot.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
