# Project Plan: Does Social Behavior Bias the Dinosaur Fossil Record?

*A replication-and-stress-test of the claim that gregarious species are systematically overrepresented in the fossil record.*

---

## 1. Summary

We will build three linked stochastic simulation models in Python: **predation**, **environmental stressors** and **taphonomy** (how a carcass becomes, or fails to become, a fossil that someone later finds). We will run 500,000+ simulated scenarios over plausible ranges of species traits and environments, and test whether gregarious species end up overrepresented in the simulated fossil record compared with solitary species.

This isn't just a rebuild. We want to know **whether the result holds, under what conditions, and which assumption causes it.** "It holds only when X" or "it flips when Y" is a valid and useful outcome.

---

## 2. Goals

### Primary goals
1. **Replicate:** build models that can test the original claim fairly, then measure whether gregarious species are overrepresented.
2. **Attribute:** find which mechanisms produce the effect (mass mortality, carcass clustering, scavenger satiation, how easy bonebeds are to discover, predation dilution).
3. **Bound:** map which parts of the parameter space produce overrepresentation, no effect, or *under*representation.

### Secondary goals
4. Build a clean, reproducible, tested codebase that anyone can rerun with one command.
5. Produce publication-quality figures and a short written report.
6. *(Stretch)* Compare model predictions against real occurrence data from the Paleobiology Database (PBDB).

### Non-goals
- Simulating specific named species or real sites in detail.
- Spatially explicit landscape simulation (we use coarse habitat categories instead).
- Claiming the model *proves* anything about real dinosaurs. It shows which assumptions imply which outcomes.

---

## 3. Research questions and hypotheses

| # | Question | H₀ (null) | H₁ (original claim) |
|---|----------|-----------|---------------------|
| RQ1 | When only social behavior differs, are gregarious species overrepresented in fossil **specimen counts**? | R = 1 | R > 1 |
| RQ2 | Are gregarious species more likely to be **detected at all** (≥1 fossil found)? | Detection ratio = 1 | > 1 |
| RQ3 | Which mechanisms drive any effect? | — | Mass mortality + clustered burial dominate |
| RQ4 | Are there realistic conditions where the effect reverses? | — | Unknown, so we search for them |

**Key metric: the representation ratio R**

```
        (fossils found from gregarious species) / (total fossils found)
R  =  ─────────────────────────────────────────────────────────────────
        (deaths of gregarious individuals)      / (total deaths)
```

Equivalently, R is the ratio of per-capita fossilization-and-discovery rates: gregarious ÷ solitary. We analyze **log R**, so 0 means no bias and the scale is symmetric.

### What counts as "the result holds"
We set these criteria **before** running the full sweep. *(Revised 2026-12-07, after the pilot and before the full sweep. See the note below.)*

**Unit of analysis: the parameter point.** Each point's R is the geometric mean of R over its 10 replicates, i.e. the mean of log R. Runs where R is undefined (a species buried no carcasses at all) are reported separately, not silently dropped.

- **Replicates:** in S1, the median point-level log R > 0 with a 95% bootstrap CI excluding 0, **and** point-level R > 1.1 in at least 75% of parameter points.
- **Partially replicates:** median R > 1 with the CI excluding 1, but either (a) R > 1.1 in under 75% of points, or (b) one ablation (S2a–d) removes most of the effect, i.e. its median log R falls below half of S1's.
- **Does not replicate:** the CI for median R includes 1, or R < 1 in most points.

**Validity check:** applying the same "R > 1.1" rule to S0 (null) points must flag **under 5%** of them. If it flags more, the threshold is measuring noise, and we add replicates before drawing conclusions.

> **Why it changed:** the original rule was "R > 1.1 in 75% of the parameter space", applied to single runs. In the pilot, single runs are noisy: 21% of *null* runs exceeded 1.1 by chance alone, so a per-run rule mixes noise with real effects. Averaging each point's replicates shrinks that noise by about √10, which makes 1.1 a meaningful effect size. The pilot also used a noisier estimator (only discovery was averaged out), so its numbers don't carry over. Preservation is now averaged out as well.

### Results (full sweep, 2026-12-07)
**Verdict: partially replicates.** S1 median point R = 1.28 (CI 1.279–1.284), R > 1.1 in 84% of points; validity check passes (0.2% of S0 points flagged). But removing group effects on predation (S2d) leaves only 21% of the effect, so the bias rests mainly on one assumption. Run `uv run python scripts/verdict.py`.

**Robustness check, not part of the verdict (R1_beta_wide):** S1's β range [0, 1] meant grouping could never *raise* per-capita predation risk. Widening β to [0, 1.5] (same 5,000 base points) gives median R = 1.22 with R > 1.1 in 70% of points, below the 75% bar. The bias falls steadily with β and reverses slightly for β > 1.25 (median R 0.98, R < 1 in 56% of points), except in very large herds (group size > 75: median R 1.23 even at β > 1). Run `uv run python scripts/robustness_beta.py`.

---

## 4. Model architecture

Each simulation run models **one paired comparison**: a gregarious species and a solitary species that are identical in every way (body mass, population size, habitat, environment) **except social behavior**. This matched-pair design isolates the effect of sociality and cuts noise a lot.

```
 ┌───────────────────┐     ┌────────────────────┐
 │  Model B          │     │  Model C           │
 │  Predator–prey    │     │  Env. stressors    │
 │  (who dies of     │     │  (catastrophes:    │
 │   predation, how  │     │   flood, drought,  │
 │   clustered)      │     │   ash, disease)    │
 └─────────┬─────────┘     └─────────┬──────────┘
           │  death events            │  death events
           │  (time, cause,           │  (time, cause,
           │   cluster size)          │   cluster size)
           └────────────┬─────────────┘
                        ▼
              ┌───────────────────┐
              │  Model A          │
              │  Taphonomy        │
              │  carcass → buried │
              │  → preserved →    │
              │  discovered       │
              └─────────┬─────────┘
                        ▼
          fossils found per species → R, detection
```

Background (non-predation, non-catastrophe) mortality is handled in a shared population module that feeds Model A.

### Implementation approach
- **Cohort-level stochastic simulation** for the big sweep: binomial and Poisson draws on group counts instead of tracking every animal. This is fast enough for 500k+ runs on a laptop.
- **A small agent-based version** of the same rules, used only to check that the cohort version gives the same answers.
- Time step: **1 year**. Run length: **200 years** (with a 50-year burn-in that is discarded).

---

### Model A: Taphonomy (fossilization pipeline)

**Input:** a list of death events, each with `(time, cause, cluster_size k, habitat)`.

**Process:** each carcass cluster faces a race between **destruction** (scavenging and weathering) and **burial**:

1. **Burial time** `T_b ~ Exponential(rate = λ_burial[cause, habitat])`
   - Floods and ashfall cause near-instant burial; background deaths in uplands bury slowly.
2. **Destruction time** `T_d ~ Exponential(rate = λ_scav · s(k))`
   - `s(k) = k^(−σ)` is **scavenger satiation**: per carcass, scavengers destroy less when there are many carcasses at once.
   - We sweep **σ ∈ [−0.3, 0.6]**. Negative σ means clusters *attract* more scavengers, which is the adversarial case.
3. If `T_b < T_d`, the carcass is buried. It is then **preserved** with probability `p_pres[habitat]`, which depends on sediment type.
4. **Discovery:** a preserved cluster of n carcasses is found with probability
   `P_disc(n) = 1 − (1 − d)^(n^γ)`
   - γ = 1: each carcass is independently findable.
   - γ < 1: bonebeds are less than additive.
   - γ = 0: discovery doesn't depend on cluster size.
   - **Sweep γ ∈ [0, 1].** This is a key assumption, so we never fix it.
5. If discovered, each preserved carcass in the cluster counts as one specimen. We also record **specimen** counts and **site** counts separately.

**Output:** per species: specimens found, sites found, detected (yes/no).

---

### Model B: Predator–prey dynamics

**State:** prey population `N` (per species), predator population `P`, group size `g` (g = 1 for solitary).

**Per-individual annual predation risk:**
```
risk(g) = 1 − exp( −a · P · g^(β−1) · v(g) )
```
- `g^(β−1)` combines **detectability** (larger groups are easier to find, scaling as g^β) with **dilution** (each individual's risk is shared across the group, the 1/g factor).
- `v(g) = 1 / (1 + κ·(g − 1))` is the **vigilance** benefit (more eyes on predators).
- Sweep β ∈ [0, 1] and κ ∈ [0, 0.1].

**Dynamics:** stochastic, discrete-time, with Beverton–Holt prey births (logistic growth is chaotic at annual steps). Deaths are drawn from binomial distributions.

> **As built (changed from the original plan):**
> - **Each species gets its own predator population** with identical traits, not one shared population. A shared predator would let one prey species change the other's mortality ("apparent competition") and muddy the paired comparison.
> - **Calibrated parameterization:** instead of sweeping the raw attack rate, the sweep sets `predation_share`, `predator_equilibrium` and `predator_survival`. The attack rate and predator conversion are then solved so the solitary species sits at its target equilibrium. Verified: across 12 seeds, N ≈ 5,000, P ≈ 100 and predation share ≈ 0.30, as targeted.
> - **New swept assumption, `predator_specialization` ∈ [0, 1]:** the share of predator recruitment that comes from this prey. At 1, predators can starve when herds are well protected; at 0, generalist predators are sustained by other prey.
> - **Predator kills are partly eaten** before entering taphonomy: `cause_scavenging_multiplier.predation` ∈ [1, 5].

**Clustering of predation deaths:** most predation kills are single animals (k = 1). With probability `p_multi` (e.g. pack ambush at a water hole), a kill takes several group members together.

**Output:** a time series of populations plus a list of predation death events with cluster sizes.

---

### Model C: Environmental stressors

**Event types:** flood, drought, volcanic ash, and disease outbreak.
- Each type occurs as a Poisson process with rate `λ_k` (per year).
- Each event has a **footprint** `f_k`, the fraction of the range it hits, and a **lethality** `m_k ~ Beta(α, β)`.

**The key asymmetry:**
- **Gregarious:** a whole group is either inside the footprint or outside it. Deaths are **correlated** and come as clusters of size up to g, which produce bonebeds.
- **Solitary:** each animal is inside or outside the footprint independently. Deaths are scattered single carcasses (k = 1).
- **The expected number of deaths is the same for both.** Only the variance and clustering differ. This keeps the comparison fair.

**Event-specific burial:** floods and ash also set `λ_burial` to fast for their victims. Drought deaths cluster at water sources, so they get moderate burial plus high scavenging.

**Output:** a list of catastrophe death events `(time, cause, cluster_size, habitat)`.

---

## 5. Parameters

All parameters live in `config/params.yaml`. Each has a range, a distribution and a source or justification. Values below are **starting placeholders**. In Phase 1 we replace or justify each one from the literature and record the citation.

| Parameter | Symbol | Range (placeholder) | Notes / sources to check |
|---|---|---|---|
| Gregarious group size | g | 5 – 200 (log-uniform) | Bonebed MNI counts (e.g. *Centrosaurus*, *Maiasaura*) |
| Body mass | M | 50 – 10,000 kg (log) | Affects scavenging, burial, preservation |
| Carrying capacity | K | 500 – 20,000 | Allometric density scaling |
| Background mortality | μ₀ | 0.05 – 0.25 /yr | Life-history estimates |
| Predator attack rate | a | sweep | Calibrate to give 10–50% of deaths from predation |
| Detectability exponent | β | 0 – 1 | Group-living literature |
| Vigilance strength | κ | 0 – 0.1 | |
| Catastrophe rates | λ_flood … | 0.01 – 0.5 /yr | Paleoenvironment literature |
| Footprint | f | 0.01 – 0.5 | |
| Burial rates | λ_burial | per cause × habitat | Actualistic taphonomy (modern carcass studies) |
| Scavenging rate | λ_scav | sweep | Modern scavenging studies |
| Scavenger satiation | σ | −0.3 – 0.6 | **Key assumption, swept** |
| Preservation prob. | p_pres | 0.001 – 0.1 by habitat | |
| Discovery prob. | d | 0.001 – 0.05 | |
| Discovery scaling | γ | 0 – 1 | **Key assumption, swept** |
| Habitat | — | floodplain / upland / coastal | Categorical |

---

> **v2 parameters (2026-12-07):** after the v1 sweep, every range was revisited against the literature (sources inline in `config/params.yaml`). The table above shows the v1 placeholders; v1 config and results are archived in `archive/v1/`. The main changes:
> - Carcass destruction is much slower: 0.2–10/yr instead of 5–50/yr, because theropods rarely processed bone and bones persist for years.
> - Burial rates are lower.
> - Group size goes up to 500.
> - β is widened to 0–1.5.
> - The predator-kill scavenging multiplier is 1–3 instead of 1–5.
> - Catastrophe ranges are anchored to the Mara drownings and the Amboseli drought.
>
> The pre-registered criteria are unchanged and are applied to v2 in the same way.
>
> **v2 results (2026-12-07):** S1 median R 1.121 (CI 1.119–1.123); R > 1.1 in 55.2% of points, R < 1 in 15.8%; S0 validity check 0.0%.
> S2d keeps 34% of the effect and S2a keeps 45%. Verdict: **partially replicates**, now failing both the 75% bar and the single-assumption check.
> Details are in REPORT.md and `results/tables/verdict_v2.txt`.
>
> **v2.1 (2026-12-07):**
> - **σ constrained:** the evidence-based range is 0–0.4 (subset of the S1 sweep; no rerun needed). Median R 1.159, R > 1.1 in 65% of points; the verdict is unchanged.
> - **Shared site fate (P1 scenarios):** with rho = 1, specimens per death are 1.88× but sites per death are 0.89×. The specimen gain runs through gamma. The ABM agrees (2.07 / 0.87).
> - **Phase 6 done:** the agent-based model at 200 points × 10 replicates × 6 scenarios agrees with the cohort model (median R 1.147 vs 1.149, r = 0.96, ablation effect-kept within 9 points).

## 6. Experimental design

### Sampling
- **Latin hypercube sampling** (`scipy.stats.qmc.LatinHypercube`) over all continuous parameters.
- **50,000 parameter points × 10 stochastic replicates = 500,000 runs** for the main sweep.
- A separate **Saltelli sample** (≈ 4,096 × (2D + 2) points) for Sobol sensitivity analysis.
- Every run gets a deterministic seed derived from `(master_seed, point_id, replicate)`, so any run can be reproduced exactly.

### Scenario sets

| Set | Name | What changes | Purpose |
|---|---|---|---|
| S0 | **Null** | g = 1 for both species | Sanity check: R must ≈ 1 |
| S1 | **Full model** | All mechanisms on | Main result |
| S2a | No catastrophes | λ_k = 0 | Is it all mass mortality? |
| S2b | No satiation | σ = 0 | Is it scavenger satiation? |
| S2c | No discovery bonus | γ = 0 | Is it bonebed findability? |
| S2d | No predation effects | β = 1, κ = 0 | Is it predation dynamics? |
| S2e | All of the above off | — | Should collapse to R ≈ 1 |
| S3 | **Adversarial** | σ < 0, uplands, high drought, low flood | Can the effect reverse? |

S0, S2 and S3 each get about 50,000 runs, so the total is about 800k runs.

### Output storage
One row per run in **Parquet**, partitioned by scenario. Each row holds all input parameters plus deaths, specimens, sites and detection for each species, along with R and log R.

---

## 7. Analysis plan

Done in `scripts/analyze.py`, with all statistics computed from the saved Parquet files and no reruns.

1. **Descriptive:** distributions of log R per scenario, median and IQR, and the share of runs with R > 1.
2. **Effect sizes (headline numbers):**
   - Median log R with a 95% bootstrap CI (10,000 resamples, clustered by parameter point).
   - Cohen's d of per-capita fossil rate, gregarious vs solitary (paired).
   - Ratio of detection probabilities.
   - *p*-values are reported but de-emphasized: with n = 500k, almost every *p* will be tiny.
3. **Regression:** `log R ~ log g + log M + σ + γ + λ_cat + β + habitat + (key interactions)`, fitted with OLS and HC3 robust errors in statsmodels. Predictors are standardized so coefficients are comparable.
4. **Correlation:** Spearman correlation matrix of parameters against log R.
5. **Global sensitivity:** Sobol first-order (S1) and total-order (ST) indices via SALib, which tell us *which assumptions drive the result*.
6. **Regime mapping:** a decision tree or partial-dependence plots to find the parameter regions where R > 1 vs R < 1.
7. **Ablation comparison:** change in median log R between S1 and each S2 variant, shown as a forest plot.
8. **Verdict:** apply the pre-registered criteria from §3.

> **As built (2026-12-07):** `scripts/analyze.py` does steps 1–7 on point-level log R (tables in `results/tables/`). Sobol (`scripts/sobol.py`): Saltelli N = 1024 over 33 inputs, 2 replicates per point. Habitat-specific burial and preservation enter as within-habitat quantiles, and body mass (unused) serves as a noise-floor dummy. The regime map is a depth-3 decision tree plus heatmaps (F5–F7). An extra robustness figure, F9, covers β > 1. Findings are in REPORT.md.

### Stretch: empirical check
Pull dinosaur occurrence data from the PBDB API. Classify taxa by the published evidence for social behavior, and compare the observed occurrence and bonebed patterns with what the model predicts. **Caveat to state clearly:** gregariousness is often *inferred from* bonebeds, which makes this comparison partly circular.

---

## 8. Validation and testing

| Test | Expectation |
|---|---|
| Null scenario (g = 1 for both) | R within ±2% of 1 (over many runs) |
| Equal expected catastrophe deaths | Mean deaths match between species; only variance differs |
| Deterministic limits | Zero scavenging → every carcass is buried; zero burial → no fossils |
| Seed reproducibility | Same seed → identical output |
| Cohort vs agent-based | Distributions of R agree (KS test, small runs) |
| Conservation | births − deaths = Δpopulation each step |
| Monotonicity | Raising preservation probability never lowers fossil count |

All of these run under `pytest` and must pass before the full sweep.

---

## 9. Deliverables

### Codebase layout
```
dino-fossil-bias/
├── pyproject.toml
├── README.md                  # how to run everything
├── config/
│   ├── params.yaml            # ranges, distributions, citations
│   └── scenarios.yaml         # S0–S3 definitions
├── src/dinosim/
│   ├── population.py          # shared population + background mortality
│   ├── predation.py           # Model B
│   ├── stressors.py           # Model C
│   ├── taphonomy.py           # Model A
│   ├── agent_based.py         # small validation version
│   ├── pipeline.py            # one paired run: params → outcomes
│   ├── sampling.py            # LHS + Saltelli + seeding
│   └── metrics.py             # R, detection, effect sizes
├── scripts/
│   ├── run_sweep.py           # parallel sweep → Parquet
│   ├── analyze.py             # stats → tables (CSV/Markdown)
│   └── make_figures.py        # all figures
├── tests/
├── results/                   # Parquet + tables (gitignored if large)
├── figures/
└── REPORT.md                  # findings write-up
```

**One-command reproduction:** `make all` (or `python -m dinosim.run_all`) runs the tests, then the sweep, the analysis and the figures.

### Figures
| # | Figure | Shows |
|---|---|---|
| F1 | Model schematic | How Models A/B/C connect |
| F2 | Violin/ridge plot of log R by scenario | Headline result + ablations at a glance |
| F3 | Forest plot of effect sizes (S1, S2a–e, S3) | Which mechanism matters, with CIs |
| F4 | Tornado chart of Sobol ST indices | Which assumptions drive the result |
| F5 | Heatmap: group size × catastrophe rate → median R | Where the effect is strong or weak |
| F6 | Heatmap: σ × γ → median R | The two key taphonomy assumptions |
| F7 | Regime map (decision-tree regions) | Where R > 1 vs R < 1 |
| F8 | Example time series from one run | Intuition for what a single simulation looks like |
| F9 | *(stretch)* Model vs PBDB | Empirical comparison |

Style: one consistent Seaborn theme, a colorblind-safe palette, and exports in both PNG and SVG.

### Report (`REPORT.md`, ~4–6 pages)
1. Question and original claim
2. Model description, assumptions and parameter sources
3. Results: verdict against the pre-registered criteria
4. What drives the effect (sensitivity and ablations)
5. When it fails or reverses
6. Limitations
7. Conclusion

---

## 10. Phases and milestones

| Phase | Work | Done when |
|---|---|---|
| **0. Setup** | Repo, environment, pyproject, CI-style `pytest` run | `pytest` runs green on an empty suite |
| **1. Parameters** | Literature pass; fill `params.yaml` with ranges and citations | Every parameter has a range and a justification |
| **2. Model A** | Taphonomy pipeline + tests | Null and deterministic-limit tests pass |
| **3. Model C** | Stressors with the equal-expectation property | Mean-deaths-match test passes |
| **4. Model B** | Predator–prey dynamics | Populations stable over a sensible range; conservation test passes |
| **5. Integration + pilot** | `pipeline.py`, a 10k-run pilot, check runtime | Pilot R distribution looks sane; runtime estimate for the full sweep |
| **6. Validation** | Agent-based version, cross-check | KS test agrees |
| **7. Full sweep** | S0–S3, ≈800k runs, parallel | Parquet files written, null scenario R ≈ 1 |
| **8. Analysis** | Stats, Sobol, regime mapping | Tables generated, verdict determined |
| **9. Figures + report** | F1–F8, REPORT.md | Report complete and reproducible from one command |
| *10. Stretch* | PBDB comparison | F9 + report section |

**Rule:** don't look at S1 results until S0 passes. That keeps us honest.

---

## 11. Tech stack

- **Python 3.12**
- **NumPy** (vectorized simulation, `np.random.Generator`)
- **SciPy** (`qmc` sampling, distributions, KS tests)
- **pandas + PyArrow** (Parquet I/O)
- **statsmodels** (regression)
- **SALib** (Sobol sensitivity)
- **scikit-learn** (decision-tree regime mapping)
- **Matplotlib + Seaborn** (figures)
- **joblib** or `multiprocessing` (parallel sweep)
- **pytest** (tests)
- **PyYAML** (config)

**Performance target:** a whole paired run in under 5 ms (cohort-level, vectorized), so 800k runs take under about 10 minutes on 8 cores.

---

## 12. Risks and mitigations

| Risk | Mitigation |
|---|---|
| The result is built into the model's assumptions | Equal-expectation design, ablations, adversarial scenarios, Sobol analysis |
| Parameter values are poorly constrained | Wide ranges, sensitivity analysis, citations recorded per parameter |
| Huge n makes everything "significant" | Lead with effect sizes and CIs, not *p*-values |
| Cohort simplification hides real dynamics | Cross-check against the agent-based version |
| PBDB comparison is circular | Treat it as illustrative only and state the caveat in the report |
| Scope creep | Stretch goals clearly separated; phases have done-criteria |

---

## 13. Open questions to decide before we start

1. **Do you have the original code, paper or poster?** If so, matching its assumptions first would let us do a strict replication before the stress test.
2. **Is the PBDB empirical check in scope**, or should it stay a stretch goal?
3. **Time budget:** is this a weekend project or a multi-week one? That decides how deep Phase 1 (literature) goes.
4. **Output format:** is `REPORT.md` enough, or do you want a Jupyter notebook or a PDF write-up?
