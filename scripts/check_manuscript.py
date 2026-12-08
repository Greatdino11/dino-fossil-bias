"""Check the manuscript's key numbers against the archived point-level results.

Recomputes each number from results/point_level/*.csv.gz (a separate path from the scripts that
wrote the tables) and checks that the number, as printed, appears in paper/manuscript.md.

    uv run python scripts/check_manuscript.py      # exit code 1 if any check fails
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PL = ROOT / "results" / "point_level"
TEXT = (ROOT / "paper" / "manuscript.md").read_text()
LOG11 = np.log(1.1)
_cache: dict[str, pd.DataFrame] = {}


def P(name: str) -> pd.DataFrame:
    if name not in _cache:
        _cache[name] = pd.read_csv(PL / f"{name}.csv.gz", index_col="point_id")
    return _cache[name]


def lr(name, col="log_R"):
    return P(name)[col].dropna()


def kept(full, abl, mask=None, col="log_R"):
    f, a = lr(full, col), lr(abl, col)
    if mask is not None:
        f = f[f.index.isin(mask)]
    c = f.index.intersection(a.index)
    return a[c].median() / f[c].median()


def evidence(name):
    p = P(name)
    return p.index[p["taphonomy.discovery_gamma"].between(0.5, 1) & p["taphonomy.satiation_sigma"].between(0, 0.4)]


def pct(x):
    return f"{round(100 * x)}%"


def med(s, nd=2):
    return f"{np.exp(s.median()):.{nd}f}"


def main() -> None:
    s1 = lr("S1_full")
    sig = P("S1_full")["taphonomy.satiation_sigma"]
    s1c = s1[sig.reindex(s1.index).between(0, 0.4)]
    checks = [
        ("S1 median R", med(s1, 3)),
        ("S1 share R > 1.1", pct((s1 > LOG11).mean())),
        ("S1 share R < 1", pct((s1 < 0).mean())),
        ("Null share R > 1.1", pct((lr("S0_null") > LOG11).mean())),
        ("Kept, no catastrophes", pct(kept("S1_full", "S2a_no_catastrophes"))),
        ("Kept, no satiation", pct(kept("S1_full", "S2b_no_satiation"))),
        ("Kept, no discovery bonus", pct(kept("S1_full", "S2c_no_discovery_bonus"))),
        ("Kept, no predation effect", pct(kept("S1_full", "S2d_no_predation_effects"))),
        ("σ 0–0.4 median R", med(s1c, 3)),
        ("σ 0–0.4 share R > 1.1", pct((s1c > LOG11).mean())),
        ("σ 0–0.4 share R < 1", pct((s1c < 0).mean())),
        ("σ 0–0.4 kept, no catastrophes", pct(kept("S1_full", "S2a_no_catastrophes", s1c.index))),
    ]
    abm_ids = lr("abm_S1_full").index
    checks += [("ABM median R", med(lr("abm_S1_full"), 3)),
               ("Cohort median R on ABM points", med(lr("S1_full").reindex(abm_ids).dropna(), 3)),
               ("ABM vs cohort r", f"{np.corrcoef(lr('abm_S1_full'), lr('S1_full').reindex(abm_ids))[0, 1]:.2f}")]
    for sc in ("P1_rho0", "P1_rho05", "P1_rho1"):
        checks += [(f"{sc} specimens per death", med(lr(sc))),
                   (f"{sc} sites per death", med(lr(sc, "log_R_sites_per_death")))]
    for r, sc in (("0.5", "P1_rho05"), ("1", "P1_rho1")):
        ev = evidence(sc)
        e = lr(sc)[lambda s: s.index.isin(ev)]
        checks += [(f"ρ {r} evidence median R", med(e)), (f"ρ {r} evidence share > 1.1", pct((e > LOG11).mean())),
                   (f"ρ {r} evidence sites per death", med(lr(sc, "log_R_sites_per_death")[lambda s: s.index.isin(ev)]))]
        tag = r.replace(".", "")
        for name, abl in (("no catastrophes", f"P2_rho{tag}_S2a_no_catastrophes"), ("no discovery bonus", "S2c_no_discovery_bonus"),
                          ("no satiation", f"P2_rho{tag}_S2b_no_satiation"), ("no predation effect", f"P2_rho{tag}_S2d_no_predation_effects")):
            checks += [(f"ρ {r} kept, {name} (all)", pct(kept(sc, abl))),
                       (f"ρ {r} kept, {name} (evidence)", pct(kept(sc, abl, ev)))]
    for sc, label in (("abm_P2_rho1_S2a_no_catastrophes", "ABM ρ 1 kept, no catastrophes"),
                      ("abm_P2_rho1_S2b_no_satiation", "ABM ρ 1 kept, no satiation"),
                      ("abm_P2_rho1_S2d_no_predation_effects", "ABM ρ 1 kept, no predation effect")):
        checks.append((label, pct(kept("abm_P1_rho1", sc))))
    for sc in ("P1_rho0", "P1_rho05", "P1_rho1"):  # death-free prediction: specimens per discovered site
        sps = (lr(sc) - lr(sc, "log_R_sites_per_death")).dropna()
        checks.append((f"{sc} individuals per site (prediction)", med(sps)))

    fails = 0
    for label, value in checks:
        ok = value in TEXT
        fails += not ok
        print(f"{'ok ' if ok else 'MISSING'}  {label:45s} {value}")
    print(f"\n{len(checks) - fails}/{len(checks)} numbers found in the manuscript")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
