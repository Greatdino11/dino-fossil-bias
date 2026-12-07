# dino-fossil-bias

Stochastic simulations testing whether gregarious dinosaur species are overrepresented
in the fossil record relative to solitary species. See [PLAN.md](PLAN.md) for the full design.

## Setup

```bash
uv sync
```

## Run tests

```bash
uv run pytest
```

## Status

- [x] Phase 0: project setup
- [x] Phase 1 (started): parameter config with placeholder ranges (`config/params.yaml`)
- [x] Phase 2: Model A (taphonomy) + null / limit tests
- [x] Phase 3: Model C (environmental stressors) + combined C→A tests
- [x] Phase 4: Model B (predator–prey) + paired yearly population loop
- [x] Phase 5: pipeline + pilot
- [x] Phase 7: full sweep (850k runs, 0 errors) — `uv run python scripts/verdict.py`
- [x] Robustness: groups may attract predators (β up to 1.5) — `uv run python scripts/robustness_beta.py`
- [x] Phase 8: analysis — `scripts/analyze.py` (tables in `results/tables/`), `scripts/sobol.py`
- [x] Phase 9: figures (`scripts/make_figures.py` → `figures/`) and [REPORT.md](REPORT.md)
- [x] Phase 1: literature-based parameter ranges (v2, `config/params.yaml`); v1 archived in `archive/v1/`
- [x] v2 rerun: sweep, verdict, analysis, figures, report (median R 1.12; partially replicates — see REPORT.md)
- [x] Phase 6: agent-based cross-check (`src/dinosim/abm.py`, `scripts/crosscheck_abm.py`; r = 0.96 vs cohort model)
- [x] Shared site fate + occurrence counts (`scripts/preservation_corr.py`; rho = 1: specimens/death 1.88×, sites/death 0.89×; ABM agrees)
- [x] Raw fossil-count ratio (`scripts/abundance.py`; median 1.26×, predation-dependent)
- [x] Scavenger satiation constrained by field evidence (`scripts/sigma_constrained.py`; σ 0–0.4 → median R 1.16)
- [ ] Stretch: PBDB comparison
