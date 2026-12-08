# dino-fossil-bias

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24963780.svg)](https://doi.org/10.5281/zenodo.24963780)

Are gregarious dinosaurs overrepresented in the fossil record? This repository holds two independently built stochastic models of matched species pairs (a gregarious species and an otherwise identical solitary twin), together with their tests, configuration, analysis scripts, results and the manuscript built from them.

**Paper:** Deepak, A. *Does herd living bias the dinosaur fossil record? Simulation shows the answer depends on mass death and on what is counted.* Manuscript in preparation for *Paleobiology* ([`paper/manuscript.md`](paper/manuscript.md)).

## Main results

- **Per death, the bias is modest.** Gregarious species leave a median of 12% more fossils per death (16% with scavenger satiation constrained by field evidence). The edge exceeds 10% at only 55% of parameter points and reverses at 16%. It depends on predator protection in groups and on scavenger satiation at carcass piles.
- **In raw counts it is larger, but conditional.** Raw fossil counts are about 1.26–1.30× larger, but only if herd living raises population size through additive predation.
- **Shared site fate changes the picture.** If carcasses buried together share one preservation fate, as mass-death bonebeds suggest, the *specimen* bias reaches 2.6–3.7× per death within evidence-based ranges. The *locality* bias is then absent (0.95–0.99×), and the specimen bias rests almost entirely on catastrophic mass death.
- **The agent-based model agrees.** It has persistent herds, spatial catastrophes and month-by-month carcass fates, and it reproduces every result.

So gregarious taxa are overrepresented only conditionally, and in specimen counts rather than locality counts. The full analysis is in [`REPORT.md`](REPORT.md).

## Repository layout

| Path | Contents |
|---|---|
| `src/dinosim/` | Cohort model (`pipeline.py`, `taphonomy.py`, `predation.py`, `stressors.py`, `population.py`), agent-based model (`abm.py`), sweep runner |
| `tests/` | 95 unit tests: null, limiting, conservation and analytic cases |
| `config/` | Parameter ranges with sources (`params.yaml`) and scenario definitions (`scenarios.yaml`) |
| `scripts/` | Sweeps, verdicts, sensitivity analyses, figures, paper tables, Word export |
| `results/tables/` | Every table in the paper and report |
| `results/point_level/` | One row per parameter point and scenario (sampled parameters + outcome means), enough to recompute every table |
| `figures/` | Report figures; `paper/figures/` has the journal set (Fig1–6, SupplementaryFigure1–6), `paper/tables/` the separate table files |
| `paper/` | Manuscript, ODD protocol for the agent-based model, supplementary tables, PBDB pilot note, cover letter |
| `archive/v1/` | First sweep with placeholder parameter ranges |
| `PLAN.md` | Analysis plan with the pre-specified criteria |

## Setup and tests

Requires Python 3.12 and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run pytest
```

## Reproducing the paper

**Checking the numbers without rerunning.** `results/point_level/*.csv.gz` has every parameter point of every scenario with its outcome means (log R, expected specimens and sites, deaths). Medians, shares and paired ablations in the paper can be recomputed from these files directly.

**Full rerun.** About 1.5 million runs, roughly 10–12 hours on a 10-core laptop. Follow the "Reproduce" section at the end of [`REPORT.md`](REPORT.md). Run-level outputs are written as parquet to `results/<scenario>/`; those files (~430 MB) are not in git, and `scripts/export_point_data.py` condenses them into `results/point_level/`. Seeds are fixed (`SeedSequence(20261207)`; agent-based model `20261208`), so reruns reproduce the archived numbers. With run-level results in place, the paper's outputs take minutes:

```bash
uv run python scripts/make_figures.py      # figures/ and paper/figures/
uv run python scripts/paper_tables.py      # paper/supplement_tables.md
uv run python scripts/export_docx.py       # paper/*.docx (macOS)
```

The Paleobiology Database pilot (`scripts/pbdb_pilot.py`) needs the occurrence file described in that script's header, downloaded to `data/raw/pbdb/`.

## Citation

See [`CITATION.cff`](CITATION.cff). Please cite the paper once published, and this software by its Zenodo DOI: [10.5281/zenodo.24963780](https://doi.org/10.5281/zenodo.24963780) (all versions; v1.0.0, used for the paper, is [10.5281/zenodo.24963781](https://doi.org/10.5281/zenodo.24963781)).

## License

MIT; see [`LICENSE`](LICENSE). Paleobiology Database data are CC BY 4.0 and are not redistributed here.
