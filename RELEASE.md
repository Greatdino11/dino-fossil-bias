# Release and submission checklist

Steps to publish the code, get a DOI and submit the paper. The steps marked **(you)** need your accounts; the rest are done.

## 1. Publish the code on GitHub (you)

1. Create an empty **public** repository on GitHub (for example `dino-fossil-bias`). Don't add a README, license or .gitignore there; they already exist here.
2. Push from this folder:
   ```bash
   git remote add origin https://github.com/Greatdino11/dino-fossil-bias.git
   git push -u origin main
   ```
3. Check that GitHub shows the README, LICENSE and `paper/` folder. The run-level parquet files and `data/raw/` stay local; they're in `.gitignore`.

Note: `paper/manuscript.md` contains your email address, so it becomes public when you push. That's normal for a corresponding author.

## 2. Get a DOI from Zenodo (you)

1. Sign in at zenodo.org with your GitHub account, and link your ORCID in your Zenodo profile.
2. In Zenodo → GitHub, switch the toggle on for this repository.
3. On GitHub, create a release: tag `v1.0.0`, title "v1.0.0 – manuscript submission". Zenodo archives it automatically and uses the metadata in `.zenodo.json`.
4. Copy the DOI Zenodo gives you (the "concept" DOI covers all versions; the version DOI pins this release).

## 3. Fill in the links (ask me, or edit by hand)

- `paper/manuscript.md`, Data availability: replace `[TODO: repository URL; Zenodo DOI]`.
- `CITATION.cff`: uncomment `repository-code` and `doi`.
- Regenerate the Word files: `uv run python scripts/export_docx.py`.
- Commit, push, and make a `v1.0.1` release if you want the archived copy to include the filled-in links.

## 4. Submit to Paleobiology (you)

Submit through the journal's online system (linked from the Paleobiology page on cambridge.org). Have ready:

| Item | File |
|---|---|
| Manuscript | `paper/manuscript.docx` |
| Figures 1–6 (separate files) | `paper/figures/Fig1.pdf` … `Fig6.pdf` (PNG at 300 dpi also available) |
| Supplementary material | `paper/supplement_tables.docx`, `paper/ODD_abm.docx`, `paper/figures/SupplementaryFigure1.pdf` … `SupplementaryFigure6.pdf`, `paper/supplementary_figures.docx` (captions) |
| Cover letter | `paper/cover_letter.docx` |
| Data availability | Zenodo DOI from step 2 |
| ORCID | 0009-0008-1826-1328 |

Before submitting, check the journal's current author instructions for word limits, reference style and figure formats. The manuscript uses a generic author–year style, and the journal may ask for its house style at acceptance. Also check its AI-use policy against the statement in the acknowledgments.
