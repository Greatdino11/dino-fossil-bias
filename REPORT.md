# Are gregarious dinosaurs overrepresented in the fossil record? A simulation re-test

*Report v2.6, 2026-12-07. This version uses literature-based parameter ranges, constrains scavenger satiation with field evidence (§5.1), adds an independent agent-based cross-check (§6), reports raw fossil counts alongside fossils per death (§3.1), tests shared site fate and occurrence counts (§5.3), narrows ρ and γ with field and literature evidence (§5.4), and applies the full pre-registered verdict under shared site fate (§5.5). The v1 report, which used placeholder ranges, is in `archive/v1/REPORT.md`. Everything here can be reproduced from this repository (see "Reproduce" at the end).*

## In plain terms

Animals that live in herds do tend to leave slightly more fossils per death than solitary animals, but only slightly and not reliably. In a typical scenario a herd species gets about **12% more** of its deaths into the fossil record. That edge disappears or reverses in about one scenario in six. It shows up because herd animals are less often killed by predators (predator kills rarely fossilize) and because mass deaths can overwhelm scavengers. Change either of those assumptions and most of the edge goes away. Limiting scavenger behaviour to what field studies support raises the edge to about 16%, but doesn't change the picture. A second, independently built simulation gives the same answer. "Systematically overrepresented" overstates it *per death*.

Counting raw fossils instead, which is what a collector sees, the edge roughly doubles to about **26%** (30% under the field-supported scavenger range), because herd species also keep larger populations. But nearly all of that extra comes from one assumption: that fewer predator deaths means more animals alive. If predation in big dinosaurs mostly removed animals that would have died anyway, the raw-count edge shrinks back to the per-death one.

One more twist: if a burial site tends to keep all of its skeletons or none (which giant bonebeds suggest), herd species get far *more specimens* (roughly 1.6–2× per death) but turn up in slightly *fewer fossil localities* (about 0.9×). So whether herd dinosaurs look overrepresented can depend on whether you count bones or count sites.

The field evidence we could find favours that all-or-nothing case and says that richer sites are clearly easier to find. On those evidence-based ranges, herd species leave about **2.6–3.7× more specimens per death** (in 97–99% of scenarios), but turn up in **about the same number of localities** per death (0.95–0.99×). That specimen edge rests almost entirely on mass deaths: without catastrophes it nearly disappears.

## Summary

- **Verdict: partially replicates, and more weakly than in v1.** Across 50,000 parameter points (500,000 runs) of the full model, median R = **1.121** (95% CI 1.119–1.123). The effect is statistically clear but modest. It clears R > 1.1 at only **55%** of points (the pre-registered bar was 75%), and R < 1 at 16%.
- **Two pathways carry most of it.** Switching off the group effect on predation keeps only **34%** of the median effect. Switching off catastrophes keeps 45% and causes the largest average drop. Satiation and the bonebed discovery bonus each account for about a quarter. With everything off, R = 1.000.
- **What sets the size of the effect** is mainly whether carcass piles overwhelm scavengers (satiation σ; Sobol total-order index 0.51) and group size (0.32), then habitat, the carcass destruction rate and whether herds attract predators (β).
- **It fails in identifiable conditions.** Where carcass piles *attract* scavengers (σ < 0) and predators kill few animals, median R ≈ 1.01. Where groups attract predators more than proportionally (β > 1.25), median R ≈ 1.01 and R < 1 at 47% of points. In the adversarial scenario R = 1.02.
- **It is strongest in very large herds with satiated scavengers.** With σ > 0.3, groups of more than 50 animals and β < 1, median R = 1.46 and 94% of points clear 1.1.
- **Constraining satiation to the field evidence (σ 0–0.4) strengthens the effect but doesn't change the verdict.** Median R is 1.16, with R > 1.1 at 65% and R < 1 at 8% of points. Removing catastrophes then leaves 35% of the effect (§5.1).
- **An independent agent-based model reproduces the result.** On 200 shared points it has persistent herds, spatial catastrophes, discrete predator attacks and month-by-month carcass fates. Median R is 1.147 vs the cohort model's 1.149, the point-by-point correlation is r = 0.96, and the effect kept under each ablation matches within 0–9 points (§6).
- **On raw fossil counts the effect is larger but even more dependent on predation (§3.1).** The gregarious species also keeps a 23% larger population, because it loses fewer animals to predators. So its total fossil count is a median **1.26×** the solitary twin's (R > 1.1 at 74% of points; 1.30× and 80% with σ constrained). That clears the 75% bar. But switching off the group effect on predation leaves only 16% of it, so the verdict is still partially replicates.
- **Shared site fate changes the picture, and the direction depends on the counting unit (§5.3).** If carcasses buried together are preserved or lost together, the specimens-per-death bias jumps to 1.6–1.9×, with R > 1.1 at 86–89% of points. But the bias in *occurrences* (sites per death) reverses to 0.89–0.94. The specimen gain runs almost entirely through the bonebed discovery bonus γ. Neither ρ nor γ has been measured directly.
- **The evidence on ρ and γ points to the strong-specimen corner (§5.4).** Mass-death bonebeds and depositional control of preservation favour ρ = 0.5–1. Float prospecting, detection theory and outcrop geometry favour γ = 0.5–1. On those ranges, with σ 0–0.4, specimens per death are **2.6× (ρ 0.5) to 3.7× (ρ 1)** with R > 1.1 at 97–99% of points. Sites per death are **0.99 and 0.95**, so occurrence counts show no bias. Under the full pre-registered verdict (§5.5, confirmed by the agent-based model) the null check passes, but removing catastrophes leaves only 4–11% of the effect, so the verdict is still **partially replicates**: under shared site fate the bias is a mass-death effect, not a general property of herds.
- **Why v2 is weaker than v1 (R 1.28 → 1.12).** The literature pass mainly slowed carcass destruction: dinosaur bones weathered over years, not weeks, because theropods rarely crushed bone. Slow destruction lets scattered solitary carcasses get buried too, so the advantage of dying in a cluster shrinks.

**One-line version:** *gregarious species are expected to be modestly overrepresented per death when group living protects against predators and carcass piles satiate scavengers; outside those conditions the bias is small, absent or reversed. In raw fossil counts it may reach about 30%, if herd living also raises population size. If bonebeds are preserved as all-or-nothing units, the specimen bias roughly doubles while the occurrence (locality) bias reverses, so the answer depends on what is counted. The available evidence favours that last case.*

---

## 1. Question and original claim

The claim being re-tested (paraphrased): three stochastic Python models of social behavior, fossilization and predator–prey dynamics, run over 500,000+ scenarios, show that gregarious species are systematically overrepresented in the fossil record relative to solitary species, supported by regression, correlation and effect-size statistics.

We don't have the original code, so this re-tests the *idea*, not that code. We built the models independently and wrote down the success criteria before the main sweep (PLAN.md §3). The experiments are designed to show not just *whether* the result holds but *why* and *when it fails*.

## 2. Model

![F1](figures/F1_schematic.png)

Each simulation is a **matched pair**: a gregarious species (group size g = 5–500) and a solitary twin (g = 1) that are identical in every other respect. They share the same catastrophe draws, and each has its own predator population with identical traits. Both run for 200 years (50 of burn-in), and every carcass goes through the same fossilization pipeline.

- **Model C, stressors.** Floods, droughts, ashfall and disease arrive as Poisson events, each with a footprint and a lethality. They strike whole groups, so a herd dies together in one cluster while solitary animals die scattered. By construction, the expected number of deaths is the same for both species; only the clustering differs.
- **Model B, predation.** Per-capita hazard is a·P·g^(β−1)·v(g). The terms are detectability (β), dilution (1/g) and vigilance (v). The attack rate and predator recruitment are calibrated so the solitary species gets a chosen predation share and predator equilibrium. Predator numbers respond to kills.
- **Model A, taphonomy.** For each death cluster there's a race between burial and destruction. Floods and ash bury almost immediately. Per carcass, destruction slows in big piles (satiation σ > 0) or speeds up (σ < 0). Predator kills start partly consumed (×1–3 destruction rate). A buried carcass is preserved with a probability that depends on habitat. How easily a site is discovered scales with its size via γ. We use *expected* specimens, exact averages over preservation and discovery, which removes most of the noise from rare fossilization.

**Outcome.** R = (expected fossils per death, gregarious) ÷ (expected fossils per death, solitary). R = 1 means no bias. Each parameter point gets 10 replicates, and its R is their geometric mean.

**Design.** A Latin hypercube over the parameter space in `config/params.yaml`. Scenarios share the same base points and random streams (common random numbers), so each comparison is paired point by point. Runs: S1 = 500,000; S0, S2a–e, S3 and R1 = 50,000 each; Sobol = 71,680. Total 971,680, with 0 failed runs. The agent-based cross-check (§6) adds 12,000 runs.

### 2.1 Parameter ranges (v2)

Every range now cites its source in `config/params.yaml`, or is marked ASSUMPTION with its reasoning. Modern East African savanna mammals stand in where dinosaur data don't exist. The main changes from v1:

| Parameter | v1 (placeholder) | v2 | Basis |
|---|---|---|---|
| Group size | 5–200 | 5–500 | Bonebed MNIs from ~8 to hundreds+ (Hilda mega-bonebed) |
| Carcass destruction rate (/yr) | 5–50 (weeks) | 0.2–10 (months to years) | Bones unrecognizable after 10–15 yr of weathering (Behrensmeyer 1978); theropod tooth marks are rare in Mesozoic assemblages (Hone & Rauhut 2010) |
| Predator-kill destruction multiplier | 1–5 | 1–3 | Theropods rarely processed bone |
| Predation share of deaths | 0.1–0.5 | 0.05–0.4 | Large prey are mostly food-limited (Sinclair et al. 2003) |
| Detectability β | 0–1 | 0–1.5 | Elk–wolf studies disagree on whether groups raise risk |
| Background mortality (/yr) | 0.05–0.25 | 0.08–0.3 | *Maiasaura* survivorship (Woodward et al. 2015) |
| Flood burial multiplier | 50–500 | 20–500 | Burial in the same or next flood |
| Floodplain burial rate (/yr) | 0.5–5 | 0.1–2 | Burial within months to a few years (Gifford & Behrensmeyer 1977) |
| Satiation σ | −0.3–0.6 | unchanged | Now anchored: in Mara mass drownings scavengers took ~6–9% of soft tissue (σ ≈ 0.3–0.4) |

## 3. Results: the pre-registered verdict

![F2](figures/F2_logR_by_scenario.png)

| Scenario | Median R | 95% CI | R > 1.1 | R < 1 |
|---|---|---|---|---|
| S0 null (both solitary) | 1.000 | 1.000–1.000 | 0.0% | 50% |
| **S1 full model** | **1.121** | **1.119–1.123** | **55.2%** | **15.8%** |
| S2a no catastrophes | 1.052 | 1.049–1.054 | 28.7% | 14.7% |
| S2b no scavenger satiation | 1.086 | 1.082–1.090 | 44.6% | 13.0% |
| S2c no bonebed discovery bonus | 1.086 | 1.082–1.091 | 46.0% | 19.9% |
| S2d no group effect on predation | 1.039 | 1.036–1.042 | 33.6% | 24.5% |
| S2e all mechanisms off | 1.000 | 1.000–1.000 | 0.4% | 49.8% |
| S3 adversarial | 1.018 | 1.015–1.021 | 19.6% | 41.2% |
| R1 groups only protect (β ≤ 1) | 1.147 | 1.142–1.154 | 63.1% | 7.9% |

*Point-level R; the CI is a bootstrap over parameter points. Full tables: `results/tables/descriptive.md`, `results/tables/verdict_v2.txt`.*

**Validity check passed.** 0.0% of null points are flagged R > 1.1 (the limit was < 5%). The all-off scenario returns R = 1.000, so the pipeline creates no bias by itself.

**Pre-registered criteria (PLAN.md §3):**
- The CI excludes 1 ✔
- R > 1.1 in ≥ 75% of points ✘ (55%)
- No single ablation removes more than half the effect ✘ (S2d keeps 34%)

→ **Partially replicates.** It fails on both counts, where v1 failed on only one.

**Is it statistically significant?** Yes. With 50,000 points the CI on the median is tight (±0.002), and the paired effect has Cohen's d = 0.66 (medium). Significance isn't the issue. The issue is that the effect is small and inconsistent across plausible parameter values.

**Effect sizes (S1)** (`results/tables/effect_sizes.md`):

| Measure | Value |
|---|---|
| Median R / geometric mean R | 1.12 / 1.19 |
| Paired Cohen's d, log fossils per death | 0.66 (medium; v1 1.17) |
| Chance the species is found at all, gregarious vs solitary | 48.8% vs 46.8% (ratio 1.04) |
| Predation share of deaths, gregarious vs solitary | 8.6% vs 22.0% |
| Catastrophe share of deaths, gregarious vs solitary | 13.2% vs 11.9% |

### 3.1 Raw fossil counts, not just fossils per death

R measures fossils **per death**: how well each species' deaths get recorded. A reader of "overrepresented in the fossil record" may instead mean the raw count: which species has more fossils? Both species of a pair share the same carrying capacity, but the gregarious species loses fewer animals to predators. So it holds a larger population, which means more deaths and more fossils. The raw-count ratio is

R_count = expected fossils (gregarious) ÷ expected fossils (solitary) = R × (deaths ratio).

Every term is already saved in the sweep, so no new runs were needed (`scripts/abundance.py`, `results/tables/abundance.md`).

| Set | Median R (per death) | Median R_count (95% CI) | R_count > 1.1 | R_count < 1 | Population ratio | Effect kept |
|---|---|---|---|---|---|---|
| S0 null | 1.000 | 1.000 | 0% | 50% | 1.00 | — |
| **S1 full** | 1.121 | **1.260 (1.256–1.263)** | **74%** | 15% | 1.23 | — |
| S1, σ 0–0.4 (evidence-based) | 1.159 | **1.304 (1.300–1.309)** | **80%** | 11% | 1.23 | — |
| No catastrophes | 1.052 | 1.189 | 70% | 14% | 1.28 | 74% |
| No satiation | 1.086 | 1.213 | 72% | 14% | 1.24 | 83% |
| No discovery bonus | 1.086 | 1.219 | 70% | 17% | 1.24 | 85% |
| **No group effect on predation** | 1.039 | **1.039** | 34% | 25% | 1.00 | **16%** |
| Everything off | 1.000 | 0.999 | 0% | 53% | 1.00 | 0% |
| S3 adversarial | 1.018 | 1.124 | 55% | 24% | 1.25 | — |

What this shows:

- **The raw-count bias is about twice the per-death bias.** In S1, 42% of it (log scale) comes from the gregarious species simply having more deaths. With σ constrained, R_count > 1.1 holds at 80% of points, which clears the pre-registered 75% bar that R fails.
- **It rests almost entirely on predation.** Without the group effect on predation, populations are equal and R_count falls to R (1.04), keeping 16% of the effect. Catastrophes, satiation and the discovery bonus each matter less on this scale. So under the pre-registered rules the raw-count result also **partially replicates**: it fails on the single-assumption criterion.
- **The agent-based model agrees.** On the same 200 points its median R_count is 1.36 vs the cohort model's 1.31, with point-by-point r = 0.95.

**Caveat: this depends on predation being additive.** In both models, every animal a predator kills is an animal lost, so less predation means a bigger population. For large herbivores that is debatable. Sinclair et al. (2003) found that prey above about 150 kg are mostly food-limited, and predation on them may be largely *compensatory*: it removes animals that would soon have died of starvation anyway. If so, herd living would barely raise population size, and R_count would shrink back toward R. Group living may also carry population costs these models leave out, such as competition within herds and faster disease spread. **We therefore treat R (per death) as the primary result and R_count as an upper bound** under fully additive predation.

## 4. What drives the effect

### Ablations

![F3](figures/F3_ablation_forest.png)

Each ablation is a paired change in log R relative to S1 on the same points (`results/tables/ablations.md`). "Kept" compares the ablated median log R with S1's.

| Turned off | Mean Δ log R (95% CI) | Effect kept | v1 kept |
|---|---|---|---|
| Catastrophes (S2a) | −0.111 (−0.118 to −0.105) | 45% | 61% |
| Satiation (S2b) | −0.067 (−0.073 to −0.061) | 74% | 82% |
| Discovery bonus (S2c) | −0.047 (−0.050 to −0.044) | 74% | 83% |
| Group effect on predation (S2d) | −0.068 (−0.070 to −0.065) | **34%** | 21% |
| Everything (S2e) | −0.172 (−0.179 to −0.165) | 0% | 0% |

- **Predation is still the pathway the typical point depends on most.** Herd members die from predators far less often (8.6% vs 22% of deaths), and predator kills fossilize poorly. Removing that leaves a third of the median effect.
- **Catastrophes are now nearly as important,** with the largest *average* drop. Their role is to create big clusters that satiate scavengers and are easy to discover. Turning off satiation and the discovery bonus each removes about a quarter of the effect.
- **The predation pathway shrank relative to v1** because the v2 predation share is lower (5–40%) and predator kills are only modestly more destroyed (×1–3).

### Sensitivity: what drives *variation* in the effect

![F4](figures/F4_sobol.png)

**Sobol indices.** A Saltelli design: 33 inputs, 35,840 points × 2 replicates (`results/tables/sobol.csv`). Body mass, which no model uses, is a dummy input; its total-order index (ST = 0.049) is the noise floor.

| Input | First-order S1 | Total-order ST | v1 ST |
|---|---|---|---|
| Scavenger satiation σ | 0.20 | **0.51** | 0.50 |
| Group size | 0.09 | **0.32** | 0.30 |
| Habitat | ≈ 0 | 0.19 | 0.18 |
| Carcass destruction rate | 0.06 | 0.18 | 0.10 |
| Burial rate (habitat quantile) | 0.02 | 0.13 | 0.14 |
| Detectability β | 0.04 | 0.12 | 0.07 |
| Preservation probability (habitat quantile) | 0.02 | 0.11 | 0.14 |
| Discovery scaling γ | 0.03 | 0.11 | 0.13 |
| Flood rate | ≈ 0 | 0.11 | 0.09 |
| Predation share | 0.01 | 0.08 | 0.14 |
| *Dummy (noise floor)* | ≈ 0 | 0.05 | 0.05 |

Three readings:
1. **The sensitivity ranking barely moved between v1 and v2.** σ and group size still dominate. The literature pass mainly shifted the *level* of R, not which assumptions matter.
2. **The model is strongly interactive.** The first-order indices sum to only 0.39. Habitat has no main effect at all; it matters only through how fast burial and preservation happen.
3. **β and the destruction rate matter more in v2.** β because its range now includes predator-attracting herds, the destruction rate because slow destruction erases the clustering advantage.

**Regression.** OLS on point-level log R with standardized predictors and HC3 errors; R² = 0.50 (`results/tables/regression.md`). The largest coefficients:
- σ: +0.127
- log group size: +0.085
- group size × σ: +0.057
- upland vs floodplain: +0.050
- log destruction rate: +0.047
- β: −0.047
- predation share: +0.034
- γ: +0.031

The Spearman correlations agree: σ 0.54, group size 0.33, β −0.28, predation share 0.19.

| Slice of S1 | Median R | R > 1.1 | R < 1 |
|---|---|---|---|
| σ −0.3 to −0.15 (piles attract scavengers) | 1.01 | 19% | 44% |
| σ 0 to 0.15 | 1.11 | 55% | 11% |
| σ 0.45 to 0.6 (strong satiation) | 1.28 | 79% | 4% |
| Group size 5–20 | 1.07 | 38% | 21% |
| Group size 150–500 | 1.24 | 71% | 11% |
| Floodplain / coastal / upland | 1.10 / 1.12 / 1.16 | 50 / 56 / 60% | 13 / 13 / 21% |

![F8](figures/F8_example_run.png)

![F5](figures/F5_groupsize_catastrophes.png)

![F6](figures/F6_satiation_discovery.png)

## 5. When it fails or reverses

### 5.1 Constraining the key unknown: scavenger satiation σ

σ drives half the variance in R (Sobol ST 0.51), so we looked for evidence to narrow it. In the model, σ sets how much each carcass's destruction rate falls as the pile grows: rate ∝ k^(−σ). The relevant destruction is **of bone**, because only that decides whether a skeleton can fossilize.

**Evidence for satiation (σ > 0).**
- At Mara River mass drownings, avian scavengers per carcass were almost two orders of magnitude fewer than at single carcasses on land (Handler et al. 2021). Those events average about 1,400 carcasses (Subalusky et al. 2017: about 6,250 carcasses a year in about 4.6 events).
- At the same events, avian scavengers consumed only about 5–9% of carcass soft tissue. The paper's nutrient budget gives about 5%; the institute's press summary gives 6–9% (Subalusky et al. 2017). By contrast, single carcasses accessible to vultures are usually consumed almost entirely: vultures consumed all but one control carcass in a Costa Rican exclusion experiment (Grootaers et al. 2025).
- Scavenger "swamping" by placing many carcasses together is a recognized artifact in carcass-persistence trials, which is why those trials space carcasses out.

If 10–100× less scavenging happens at piles of 300–1,400, the scavenger component has σ_scav ≈ 0.3–0.8.

**Evidence against it.** In experimental pig-carcass mass mortalities, decomposition *speeds up* with carcass biomass when vultures are excluded, because more biomass draws a bigger blowfly response (Mason et al. 2026). That is negative σ, but for **soft tissue**. Insects don't destroy bone.

**Dilution by weathering.** Bone is destroyed partly by scavengers (breakage, dispersal) and partly by weathering, cracking and trampling, which no pile size can satiate (Behrensmeyer 1978). Late Cretaceous ecosystems also lacked specialist bone-crushers and true vultures, so the satiable share of bone destruction was probably moderate. Suppose half of bone destruction is satiable with σ_scav = 0.5. Then at k = 100 the overall rate falls to about 0.55 of a lone carcass's, an effective σ ≈ 0.13. The plausible extremes are about 0.05 (30% satiable, σ_scav 0.33) and about 0.25 (70% satiable, σ_scav 0.7).

**Evidence-based range: σ ∈ [0, 0.4].** We found no evidence that bone destruction per carcass *rises* with pile size (σ < 0). The upper bound allows for scavenger-dominated destruction. The sweep's σ was sampled uniformly and independently of every other parameter, so the S1 points with σ in a given range are an exact random sample of that narrower space. No rerun is needed (`scripts/sigma_constrained.py`, `results/tables/sigma_constrained.md`).

| σ range | Points | Median R (95% CI) | R > 1.1 | R < 1 | Weakest ablation (effect kept) | Verdict |
|---|---|---|---|---|---|---|
| **0–0.4 (evidence-based)** | 22,222 | **1.159 (1.156–1.162)** | **65%** | 8% | no catastrophes (35%) | partially replicates |
| 0–0.2 (weathering-dominated) | 11,111 | 1.123 (1.120–1.127) | 57% | 10% | no predation effects (32%) | partially replicates |
| 0.2–0.6 (scavenger-dominated) | 22,222 | 1.238 (1.233–1.242) | 76% | 5% | no catastrophes (24%) | partially replicates |
| −0.3–0.6 (full v2 sweep) | 50,000 | 1.121 (1.119–1.123) | 55% | 16% | no predation effects (34%) | partially replicates |

Narrowing σ to the evidence strengthens the effect: median R rises from 1.12 to 1.16, and reversals halve from 16% to 8%. **But the verdict doesn't change under any defensible range.** Even when scavengers dominate bone destruction, where R > 1.1 just clears the 75% bar, removing catastrophes leaves only a quarter of the effect. The result always rests on one or two specific mechanisms.

### 5.2 Where the effect fails

![F7](figures/F7_regime_map.png)

**Regime map.** A depth-3 decision tree (`results/tables/regime_tree.txt`; 77% accuracy vs a 55% base rate) and F7 agree. The effect falls below R = 1.1 mostly where:
- carcass piles attract scavengers (σ ≲ 0) and predators cause under ~25% of deaths. Where σ < 0 and the predation share is below 19%, median R = 1.01, only 12% of points clear 1.1, and R < 1 at 42%. That's 13% of the space.
- groups attract predators (β > 1) and herds are small (under ~35).

It's strongest where σ > 0.3, groups exceed 50 animals and β < 1: median R = 1.46, and 94% of points clear 1.1. That's 11% of the space.

**Adversarial scenario (S3).** With clusters attracting scavengers, upland habitat and few floods, median R = 1.02 and R < 1 at 41% of points. That's essentially no bias.

**Groups that attract predators** (`results/tables/robustness_beta_v2.txt`). v2's main sweep already spans β 0–1.5, so it doubles as this robustness check.

![F9](figures/F9_beta_robustness.png)

| β | Median R | R > 1.1 | R < 1 |
|---|---|---|---|
| 0–0.5 | 1.16 | 66% | 7% |
| 0.5–0.9 | 1.15 | 63% | 7% |
| 0.9–1.1 | 1.11 | 53% | 11% |
| 1.1–1.25 | 1.07 | 43% | 24% |
| 1.25–1.5 | 1.01 | 30% | 47% |

Even if groups only ever protect (R1, β ≤ 1), R > 1.1 holds at only 63% of points, still below the 75% bar. With β > 1, very large herds (over ~160) keep R = 1.19, because their catastrophe clusters still swamp scavengers. Small herds (under ~16) reverse slightly (R = 0.995).

### 5.3 Shared site fate and the counting unit

**The assumption.** The main sweep treats every buried carcass as preserved independently. In reality, carcasses buried together share sediment, groundwater and chemistry, so a site tends to preserve all of them or none. We added an intra-site preservation correlation ρ:
- ρ = 0: independent carcasses, as in the main sweep.
- ρ = 1: all or nothing. The number preserved at a site with b buried carcasses is beta-binomial with the same mean b·p.

The *expected number of preserved carcasses doesn't change*; only how they are spread across sites does. We also now record the expected number of *discovered sites*, so we can compare counting units: specimens, the main measure, and occurrences, meaning localities, the unit of most locality-based databases. Scenarios P1 (ρ = 0, 0.5, 1) run on the first 5,000 base points, 10 replicates each. With ρ = 0 they reproduce S1 exactly (`scripts/preservation_corr.py`, `results/tables/preservation_corr.md`).

| Median ratio, gregarious ÷ solitary | ρ = 0 | ρ = 0.5 | ρ = 1 |
|---|---|---|---|
| Specimens per death (R) | 1.12 (55% > 1.1) | **1.59** (86%) | **1.88** (89%) |
| Total specimens | 1.26 | 1.76 | 2.08 |
| Sites per death (occurrences) | 1.06 (27% < 1) | **0.94** (69% < 1) | **0.89** (78% < 1) |
| Total sites | 1.19 | 1.01 | 0.96 |

Two things happen at once:
- **Specimens: the bias grows a lot.** Shared fate concentrates the same expected number of preserved skeletons into fewer, richer sites. Rich sites are easier to find, so more specimens are recovered.
- **Occurrences: the bias reverses.** Fewer sites survive, so the gregarious species turns up in *fewer* localities per death than its solitary twin.

**Almost all of the specimen gain runs through the discovery bonus γ.** With γ = 0 a site is no easier to find for holding more skeletons, and shared fate cannot change expected specimens at all (a tested identity):

| γ | R at ρ = 0 / 0.5 / 1 | Sites per death at ρ = 0 / 0.5 / 1 |
|---|---|---|
| 0–0.1 | 1.09 / 1.11 / 1.12 | 1.04 / 0.87 / 0.81 |
| 0.1–0.4 | 1.11 / 1.31 / 1.41 | 1.06 / 0.89 / 0.83 |
| 0.4–0.7 | 1.12 / 1.78 / 2.22 | 1.07 / 0.93 / 0.88 |
| 0.7–1 | 1.15 / 2.94 / 4.39 | 1.07 / 1.01 / 0.98 |

**How plausible are high ρ and high γ?** See §5.4, which gathers the evidence and re-scores these runs on it.

**Implication.** Whether gregarious dinosaurs look overrepresented depends on what is counted. Under shared site fate:
- in specimen counts, the bias is large (roughly 1.6–2×) and consistent;
- in occurrence counts, the bias is small and *reversed* (0.9–0.94 per death).

A study counting specimens and one counting localities could reach opposite conclusions from the same fossil record.

**The agent-based model agrees.** We ran it on the cross-check's 200 points at ρ = 0 and ρ = 1, 10 replicates each (4,000 runs, 0 errors):

| Same 200 points | ABM ρ = 0 | Cohort ρ = 0 | ABM ρ = 1 | Cohort ρ = 1 | r at ρ = 1 |
|---|---|---|---|---|---|
| Specimens per death | 1.15 | 1.15 | **2.07** | **1.93** | 0.99 |
| Sites per death | 1.07 | 1.06 | **0.87** | **0.88** | 0.95 |

![F11](figures/F11_counting_unit.png)

### 5.4 Evidence on ρ and γ

Neither quantity has been measured for dinosaurs. We looked for field and literature evidence that at least bounds them, then re-scored the P1 runs on the narrower ranges. No new runs were needed: γ and σ were sampled independently and uniformly, so a subset of points is an exact sample of a narrower range (`scripts/evidence_ranges.py`, `results/tables/evidence_ranges.md`).

**ρ (shared site fate): evidence favours 0.5–1.**
- *The burial setting, not the carcass, sets preservation.* Taphonomic features of fluvial vertebrate assemblages track the depositional environment (Behrensmeyer 1988; we have this from the paper's abstract and later citations, not the full text). Carcasses buried in one event share that environment: the same sediment, groundwater and diagenesis.
- *Mass-death bonebeds are what high ρ predicts.* The Hilda mega-bonebed records a herd of probably thousands of *Centrosaurus* drowned in one flood (Eberth et al. 2010). With independent preservation and p of 0.002–0.05, a group of 500 buried together would leave only about 1–25 preserved individuals. Bonebeds with hundreds of individuals are very unlikely that way.
- *Preservation clusters even across sites.* 13 of the ~20 ceratopsian bonebeds in Dinosaur Provincial Park sit in the lowest 10 m of the Dinosaur Park Formation (Eberth & Getty 2005). Both bonebeds and articulated skeletons there are linked to recurring coastal-plain floods (Eberth & Currie 2005). Preservation is correlated by horizon, not drawn carcass by carcass.
- *But not exactly 1.* Bonebeds are mostly disarticulated, hydraulically sorted and partly reworked, so some carcasses at a preserved site are lost. That argues against treating ρ = 1 as literal.

We found no study that measures preserved MNI against the number of animals buried, which is what would pin ρ down.

**γ (discovery bonus): evidence favours 0.5–1.**
- *Sites are found from the bone they shed.* Field practice is to spot weathered fragments ("float") on the slope and trace them uphill to the bed (AMNH field guidance; Burpee Museum). A bed with more bone sheds more float, so it is more likely to be noticed. This rules out γ ≈ 0.
- *Detection theory gives γ = 1 as the independent case.* In the Royle–Nichols model, a site holding N individuals, each detected with probability r, is detected with probability 1 − (1 − r)^N (Royle & Nichols 2003). That is our formula with γ = 1.
- *Outcrop geometry gives a lower bound near 0.5 (our own argument, not from the literature).* A bonebed of n carcasses spread over an area ∝ n is cut by the eroding outcrop face along a line. So the exposed bone grows roughly as √n, which is γ ≈ 0.5. Tightly packed, single-horizon beds would sit lower; carcasses spread through a thicker unit, higher.
- *Consistent but indirect:* in the Dinosaur Park Formation, large taxa are known mainly from articulated skeletons and small ones from isolated bones (Brown et al. 2013). Outcrop area strongly controls whether dinosaurs are detected at all (Dean et al. 2025). That acts on both species of a pair equally, so it cancels in our ratios.

**Re-scored on the evidence-based ranges** (γ 0.5–1, σ 0–0.4; 1,094 of the 5,000 P1 points):

| Median ratio, gregarious ÷ solitary | ρ = 0 | ρ = 0.5 | ρ = 1 |
|---|---|---|---|
| Specimens per death (R) | 1.18 (69% > 1.1) | **2.63** (97% > 1.1) | **3.69** (99% > 1.1) |
| Total specimens | 1.34 | 2.85 | 4.00 |
| Sites per death (occurrences) | 1.11 (12% < 1) | **0.99** (53% < 1) | **0.95** (65% < 1) |
| Total sites | 1.25 | 1.09 | 1.04 |

For comparison, with a weak discovery bonus (γ 0–0.5, all σ), specimens per death are 1.28 at ρ = 0.5 and 1.37 at ρ = 1, and sites per death are 0.89 and 0.83.

**What this means.**
- **Specimen counts:** on the evidence-based ranges the bias is large and nearly universal: 2.6–3.7× per death, with R > 1.1 at 97–99% of points and the CI far from 1. That clears the share and CI parts of the pre-registered bar; §5.5 applies the rest of it.
- **Occurrence counts:** no bias. Sites per death are 0.95–0.99; total sites 1.04–1.09.
- **The result is only as good as γ ≥ 0.5.** The lower bound rests on our geometric argument. If real bonebeds expose bone much more weakly than √n, the specimen bias falls back toward 1.3×.

### 5.5 The pre-registered verdict under shared site fate

To score §5.3–5.4 against the full pre-registered rules, we reran the null check (both species solitary) and the ablations at ρ = 0.5 and ρ = 1 on the same 5,000 base points (scenarios P2, 400,000 runs, 0 errors). "No discovery bonus" and "all off" were not rerun: both set γ = 0, where shared site fate cannot change expected specimens (a tested identity), so the existing S2c and S2e runs apply at every ρ. The evidence-based subset uses each base point's own γ and σ, so ablations that override σ keep the same points (`scripts/verdict_shared.py`, `results/tables/verdict_shared.md`).

| Specimens per death | ρ = 0.5, all | ρ = 0.5, evidence | ρ = 1, all | ρ = 1, evidence |
|---|---|---|---|---|
| Median R (95% CI) | 1.59 (1.56–1.62) | 2.63 (2.43–2.80) | 1.88 (1.83–1.94) | 3.69 (3.43–4.00) |
| R > 1.1 (need ≥ 75%) | 86% | 97% | 89% | 99% |
| Null: points with R > 1.1 (need < 5%) | 0.08% | 0% | 0.04% | 0% |
| Effect kept, no catastrophes | **11%** | **6%** | **8%** | **4%** |
| Effect kept, no discovery bonus | 18% | 12% | 13% | 9% |
| Effect kept, no satiation | 84% | 82% | 87% | 85% |
| Effect kept, no group effect on predation | 82% | 91% | 85% | 93% |
| Effect kept, all off | 0% | 0% | 0% | 0% |
| **Verdict** | partially | partially | partially | partially |

"Evidence" means γ 0.5–1 and σ 0–0.4 (1,094 points).

- **The null check passes** in every case, so shared site fate does not create a bias on its own.
- **The mechanisms swap.** With independent preservation, predation and catastrophes carried the effect, with satiation and the discovery bonus each worth about a quarter (§4). Under shared site fate, predation and satiation hardly matter (82–93% kept without them). Almost everything comes from **catastrophes together with the discovery bonus**: mass deaths create rich, all-or-nothing sites, and rich sites are easier to find. Removing either one leaves 4–18%.
- **So the verdict stays "partially replicates"**, now for a single-assumption reason rather than a weak share. The bias is large and nearly universal *given* that herds die together in catastrophes and that richer beds are found more often. It is not a general consequence of living in groups.

**The agent-based model confirms it.** On the cross-check's 200 points at ρ = 1 (8,000 more runs, 0 errors; `scripts/abm_shared.py`, `results/tables/abm_shared.md`):

| Same 200 points, ρ = 1 | Agent-based | Cohort | r |
|---|---|---|---|
| Full model, median R | 2.07 | 1.93 | 0.99 |
| Null, median R | 1.000 | 1.000 | — |
| Effect kept, no catastrophes | **7%** | **8%** | 0.86 |
| Effect kept, no satiation | 85% | 80% | 0.99 |
| Effect kept, no group effect on predation | 82% | 90% | 0.98 |

So the swap to a mass-death effect is not an artifact of the cohort model's structure.

## 6. Independent cross-check: an agent-based model

Every number above comes from one cohort model. A result can be an artifact of how a model is built, so we wrote a second, independent implementation (`src/dinosim/abm.py`, PLAN Phase 6). It answers the same question from the same parameter rows, but replaces the cohort model's main shortcuts with explicit agents:

| Cohort model | Agent-based model |
|---|---|
| Annual time step | Monthly births, deaths and predator attacks |
| Groups re-formed every year at exactly g | Persistent herds: calves stay with the mother's herd; herds split above 2g and merge below g/2 |
| Each group inside an event footprint independently | Catastrophes cover a contiguous block of a 20 × 20 landscape |
| Predation hazard applied per group | Discrete attacks per herd per month; a kill is a carcass at one spot |
| Satiation uses the pile's initial size k | Satiation uses the pile's *current* size, so protection fades as it is eaten |
| Only flood and ash victims buried fast | Floods and ashfalls also bury carcasses already lying in their footprint |

We ran it at 200 random points from the shared base sample, 10 replicates each, under the full model, the null and four ablations (12,000 runs, 0 errors; `results/tables/abm_crosscheck.md`).

![F10](figures/F10_abm_crosscheck.png)

| Same 200 points | Agent-based | Cohort |
|---|---|---|
| S1 median R (95% CI) | 1.147 (1.104–1.202) | 1.149 (1.109–1.183) |
| S1 R > 1.1 / R < 1 | 58.5% / 15.5% | 58.5% / 20.0% |
| S0 null median R | 1.000 | 1.000 |
| Effect kept, no catastrophes | 37% | 37% |
| Effect kept, no satiation | 76% | 67% |
| Effect kept, no predation effects | 25% | 26% |
| Effect kept, everything off | 0% | 0% |

Point by point, the two models' log R correlates at r = 0.96 (Spearman 0.97). The median difference is +0.005 in log R, and they put a point on the same side of R = 1.1 94% of the time.

The only notable difference: satiation contributes a little less in the agent-based model. That's expected, because there a pile loses its protection as it shrinks.

**Conclusion of the cross-check:** the result, its size, and which mechanisms it rests on are not artifacts of the cohort model's structure.

## 7. v1 vs v2

| | v1 (placeholders) | v2 (literature) |
|---|---|---|
| S1 median R | 1.282 | 1.121 |
| S1 R > 1.1 | 84% | 55% |
| S1 R < 1 | 4% | 16% |
| Cohen's d | 1.17 | 0.66 |
| Weakest ablation (effect kept) | S2d predation, 21% | S2d predation, 34% |
| S3 adversarial median R | 1.12 | 1.02 |
| Verdict | Partially replicates (single-assumption) | Partially replicates (inconsistent and single-assumption) |

Side-by-side tables: `results/tables/v1_vs_v2_*.md`.

## 8. Limitations

1. **Modern analogues stand in for dinosaurs.** Most ranges come from East African mammals, elk–wolf systems and bone-weathering studies. Several key parameters are swept as ASSUMPTION because no direct data exist: σ, γ, predator specialization and absolute preservation rates. The conclusions are statements about these ranges.
2. **A few anchors rest on secondary reports.** We checked all references' bibliographic details (2026-12-07). Three numbers could not be confirmed from the primary text and are used only qualitatively:
   - the 26% disease share of mass-mortality events (Fey et al. 2015, as reported in press coverage);
   - the 2007–09 Amboseli drought declines (wildebeest about 83% in the 2010 Kenya–Tanzania census; "more than 70%" for wildebeest and zebra in its summary);
   - the Mara scavenger share (5% in the paper's budget, 6–9% in the press release).

   None of them sets a parameter bound directly.
3. **Shared site fate is tested only as a sensitivity analysis.** The main sweep treats preservation as independent per carcass. §5.3 shows this is not innocuous: with shared site fate and a discovery bonus, the specimen bias grows sharply and the occurrence bias reverses. Neither ρ nor γ has been measured; §5.4 narrows them with indirect evidence (ρ 0.5–1, γ 0.5–1), and §5.5 shows the specimen bias then depends almost entirely on catastrophes and γ, and the γ lower bound rests on our own geometric argument. Measuring preserved MNI against animals buried (for ρ), or the chance of finding a bed against its bone content in a prospecting survey (for γ), would pin them down.
4. **The two models share parameter definitions.** The agent-based cross-check (§6) is an independent implementation of the dynamics, but it uses the same parameter vocabulary, predation calibration and exact expected-yield formula. So it tests the cohort model's structural shortcuts, not the parameter ranges or the definition of R. It covers 200 points, not the full sweep. Together the two models have 88 unit tests: null, limiting, conservation and analytic cases.
5. **Predation is additive in both models.** Fewer predator deaths always means a larger population. This barely affects R (per death), but it drives about 40% of the raw-count result (§3.1). Compensatory predation, density-dependent costs of grouping and disease transmission in herds aren't modeled.
6. **No collection or identification bias.** The models stop at "discovered".
7. **Habitat is shared within a pair**, and each pair lives in a single habitat.
8. **Circularity in any empirical test.** Dinosaur gregariousness is often *inferred from* bonebeds, so a Paleobiology Database comparison would be partly circular.

## 9. Conclusion

With literature-based parameters, the idea survives only in a weak, conditional form. Gregarious species leave about 12% more fossils per death in a typical scenario. That's statistically unambiguous but small, and it fails the pre-registered "systematic" bar: it clears R > 1.1 in only 55% of plausible scenarios and reverses in about 16%. With scavenger satiation limited to what field evidence supports, the edge is about 16%, it clears 1.1 in 65% of scenarios and reverses in 8%. That is still short of systematic. Counted as raw fossils, the edge is larger (1.26–1.30×) and clears the bar in 74–80% of scenarios. But that extra rests almost entirely on herd living raising population size through fewer predator deaths, which is uncertain for large herbivores. An independently built agent-based model reproduces these numbers and the dependence on each mechanism, so the result is not an artifact of the cohort model's simplifications.

The largest remaining uncertainty is not a mechanism but a pair of taphonomic unknowns: whether carcasses buried together are preserved together (ρ), and how much a richer site is easier to find (γ). The evidence we could find (§5.4) puts both fairly high: ρ 0.5–1 and γ 0.5–1. On those ranges gregarious species are strongly overrepresented in *specimen* counts (about 2.6–3.7× per death, in 97–99% of scenarios) but not in *occurrence* counts (0.95–0.99×). Even there the verdict stays partial (§5.5): the null check passes, but without catastrophes only 4–11% of the specimen bias remains. Under shared site fate the effect is a mass-death effect that relies on rich sites being easier to find.

The effect depends on two things being true together. Group living has to cut per-capita predation (predator kills fossilize poorly), and mass deaths have to overwhelm scavengers. How large it gets depends mostly on scavenger satiation and group size. A fair statement of the result: **gregarious species are expected to be modestly overrepresented per death (about 12–16%), mainly in very large herds whose carcass piles satiate scavengers. In raw fossil counts the bias may reach about 30%, but only if herd living substantially raises population size by reducing predation. "Systematic" overrepresentation across dinosaurs is not supported, because every version of the effect depends on one or two specific mechanisms. Whether the bias is large, small or reversed also depends on whether specimens or localities are counted, and on how bonebeds preserve. A paleobiological study should state its counting unit before interpreting abundance of gregarious taxa.**

## References

Parameter sources (details in `config/params.yaml`):

- Behrensmeyer, A.K. 1978. Taphonomic and ecologic information from bone weathering. *Paleobiology* 4:150–162. doi:10.1017/S0094837300005820.
- Behrensmeyer, A.K. 1988. Vertebrate preservation in fluvial channels. *Palaeogeography, Palaeoclimatology, Palaeoecology* 63:183–199. doi:10.1016/0031-0182(88)90096-X.
- Brown, C.M., Evans, D.C., Campione, N.E., O'Brien, L.J. & Eberth, D.A. 2013. Evidence for taphonomic size bias in the Dinosaur Park Formation (Campanian, Alberta), a model Mesozoic terrestrial alluvial-paralic system. *Palaeogeography, Palaeoclimatology, Palaeoecology* 372:108 (start page). doi:10.1016/j.palaeo.2012.06.027.
- Childress, M.J. & Lung, M.A. 2003. Predation risk, gender and the group size effect: does elk vigilance depend upon the behaviour of conspecifics? *Animal Behaviour* 66:389–398.
- Creel, S. & Winnie, J.A. 2005. Responses of elk herd size to fine-scale spatial and temporal variation in the risk of predation by wolves. *Animal Behaviour* 69:1181–1189. doi:10.1016/j.anbehav.2004.07.022.
- Dean, C.D. et al. 2025. The structure of the end-Cretaceous dinosaur fossil record in North America. *Current Biology* 35:1973–1988. doi:10.1016/j.cub.2025.03.025.
- Drumheller, S.K. et al. 2020. High frequencies of theropod bite marks provide evidence for feeding, scavenging, and possible cannibalism in a stressed Late Jurassic ecosystem. *PLOS ONE* 15:e0233115. doi:10.1371/journal.pone.0233115.
- Eberth, D.A. & Currie, P.J. 2005. Vertebrate taphonomy and taphonomic modes. In Currie, P.J. & Koppelhus, E.B. (eds), *Dinosaur Provincial Park: A Spectacular Ancient Ecosystem Revealed*. Indiana University Press.
- Eberth, D.A. & Getty, M.A. 2005. Ceratopsian bonebeds: occurrence, origins, and significance. Same volume.
- Eberth, D.A., Brinkman, D.B. & Barkas, V. 2010. A centrosaurine mega-bonebed from the Upper Cretaceous of southern Alberta: implications for behavior and death events. Pp. 495–508 in Ryan, M.J., Chinnery-Allgeier, B.J. & Eberth, D.A. (eds), *New Perspectives on Horned Dinosaurs: The Royal Tyrrell Museum Ceratopsian Symposium*. Indiana University Press.
- Erickson, G.M., Currie, P.J., Inouye, B.D. & Winn, A.A. 2006. Tyrannosaur life tables: an example of nonavian dinosaur population biology. *Science* 313:213–217.
- Fey, S.B. et al. 2015. Recent shifts in the occurrence, cause, and magnitude of animal mass mortality events. *PNAS* 112:1083–1088. doi:10.1073/pnas.1414894112.
- Gifford, D.P. & Behrensmeyer, A.K. 1977. Observed formation and burial of a recent human occupation site in Kenya. *Quaternary Research* 8:245–266.
- Grootaers et al. 2025. Vulture exclusion halves large carcass decomposition rates and doubles fly abundance. *Ecology and Evolution*.
- Handler, K.S. et al. 2021. Temporal resource partitioning of wildebeest carcasses by scavengers after riverine mass mortality events. *Ecosphere* 12:e03326. doi:10.1002/ecs2.3326.
- Hebblewhite, M. & Pletscher, D.H. 2002. Effects of elk group size on predation by wolves. *Canadian Journal of Zoology* 80:800–809. doi:10.1139/z02-059.
- Hone, D.W.E. & Rauhut, O.W.M. 2010. Feeding behaviour and bone utilization by theropod dinosaurs. *Lethaia* 43:232–244. doi:10.1111/j.1502-3931.2009.00187.x.
- Marshall, C.R. et al. 2021. Absolute abundance and preservation rate of *Tyrannosaurus rex*. *Science* 372:284–287. doi:10.1126/science.abc8300.
- Mason et al. 2026. Vultures stabilize carrion decomposition rates during mass mortality events. *Ecology* 107:e70560. doi:10.1002/ecy.70560.
- Okello, M.M. et al. 2016. Population density of elephants and other key large herbivores in the Amboseli ecosystem of Kenya in relation to droughts. *Journal of Arid Environments* 135:64–74.
- Royle, J.A. & Nichols, J.D. 2003. Estimating abundance from repeated presence–absence data or point counts. *Ecology* 84:777–790.
- Sinclair, A.R.E., Mduma, S. & Brashares, J.S. 2003. Patterns of predation in a diverse predator–prey system. *Nature* 425:288–290. doi:10.1038/nature01934.
- Subalusky, A.L. et al. 2017. Annual mass drownings of the Serengeti wildebeest migration influence nutrient cycling and storage in the Mara River. *PNAS* 114:7647–7652. doi:10.1073/pnas.1614778114.
- Woodward, H.N. et al. 2015. *Maiasaura*, a model organism for extinct vertebrate population biology. *Paleobiology* 41:503–527. doi:10.1017/pab.2015.19.

---

## Reproduce

```bash
uv sync
uv run pytest                                   # 79 tests
uv run python scripts/run_sweep.py S0_null S1_full S2a_no_catastrophes S2b_no_satiation \
    S2c_no_discovery_bonus S2d_no_predation_effects S2e_all_off S3_adversarial R1_beta_protective
uv run python scripts/sobol.py run && uv run python scripts/sobol.py analyze
uv run python scripts/verdict.py                 # pre-registered verdict
uv run python scripts/robustness_beta.py         # beta > 1 check
uv run python scripts/analyze.py                 # tables -> results/tables/
uv run python scripts/make_figures.py            # figures -> figures/
uv run python scripts/compare_versions.py        # v1 vs v2 tables
uv run python scripts/sigma_constrained.py       # verdict under evidence-based sigma ranges
uv run python scripts/abundance.py               # raw fossil-count ratio
uv run python scripts/run_sweep.py P1_rho0 P1_rho05 P1_rho1
uv run python scripts/preservation_corr.py abm   # ABM check of shared site fate
uv run python scripts/evidence_ranges.py         # rescore P1 on evidence-based rho, gamma, sigma
uv run python scripts/run_sweep.py P2_rho1_S0_null P2_rho1_S2a_no_catastrophes P2_rho1_S2b_no_satiation \
    P2_rho1_S2d_no_predation_effects P2_rho05_S0_null P2_rho05_S2a_no_catastrophes \
    P2_rho05_S2b_no_satiation P2_rho05_S2d_no_predation_effects
uv run python scripts/verdict_shared.py          # pre-registered verdict under shared site fate
uv run python scripts/abm_shared.py run && uv run python scripts/abm_shared.py compare   # ABM check (~50 min)
uv run python scripts/preservation_corr.py analyze
uv run python scripts/crosscheck_abm.py run      # agent-based cross-check (~1 h)
uv run python scripts/crosscheck_abm.py compare
```

Master seed 20261207. Every run (point, replicate) has a deterministic seed. The full sweep takes about 4½ hours on this machine.
