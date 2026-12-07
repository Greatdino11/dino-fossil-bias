# Are gregarious dinosaurs overrepresented in the fossil record? A simulation re-test

*Report date: 2026-12-07. Everything here is reproducible from this repository (see "Reproduce" at the end).*

## Summary

- **The claim partially replicates.** Across 50,000 parameter points (500,000 runs) of the full model, a gregarious species leaves a median **28% more fossils per death** than an otherwise identical solitary twin: median R = 1.28, 95% CI 1.279–1.284. R > 1 at 96% of points and R > 1.1 at 84%. These numbers pass the pre-registered bar (R > 1.1 in ≥ 75% of points).
- **But one assumption carries most of the effect.** If group living has no effect on per-capita predation risk, only **21%** of the effect remains (median R = 1.05). The bias is mainly a *cause-of-death* effect, not a *carcass-clustering* effect. In the model, solitary animals die from predators about seven times as often as herd members (30% vs 4% of non-catastrophe deaths), and predator kills rarely become fossils.
- **Mass death on its own creates no bias.** With all clustering mechanisms switched off, R = 1.00. Catastrophes matter only by feeding clusters to the scavenger-satiation and bonebed-discovery mechanisms. Each of those on its own is modest: removing either leaves about 82% of the effect.
- **What most changes the size of the effect is scavenger behavior.** Whether a big carcass pile overwhelms scavengers (σ > 0) or attracts them (σ < 0) is the largest single driver of how big R is, followed by group size and how much of the solitary species' mortality comes from predators. Sobol total-order indices: σ 0.50, group size 0.30.
- **The effect can reverse.** Allowing herds to attract predators more than proportionally (β > 1) shrinks the effect. For β > 1.25 it slightly reverses (median R = 0.98), except in very large herds. Under that assumption only 70% of points clear R > 1.1, which would fall short of the pre-registered bar.

**Bottom line.** "Gregarious species are systematically overrepresented" is true *in these models*, but it's a conditional result rather than a general law. It depends mainly on herds being safer from predators and on scavengers being overwhelmed by carcass piles. All parameter ranges are still placeholders that haven't been checked against the literature (section 6).

---

## 1. Question and original claim

The claim being re-tested (paraphrased): three stochastic Python models of social behavior, fossilization and predator–prey dynamics, run over 500,000+ scenarios, show that gregarious species are systematically overrepresented in the fossil record relative to solitary species, supported by regression, correlation and effect-size statistics.

We don't have the original code, so this is a re-test of the *idea*, not of the original code. We built the models independently, wrote down the success criteria before the main sweep (PLAN.md §3), and designed the experiments so we could find out not just *whether* the result holds but *why* and *when it fails*.

## 2. Model

![F1](figures/F1_schematic.png)

Each simulation is a **matched pair**: a gregarious species (group size g = 5–200) and a solitary twin (g = 1) that are identical in every other respect. They share the same catastrophe draws. Each has its own predator population with identical traits. Both are run for 200 years (50 of burn-in), and every carcass is passed through the same fossilization pipeline.

- **Model C, stressors.** Floods, droughts, ashfall and disease arrive as Poisson events, each with a footprint and a lethality. They strike whole groups, so a herd dies together in one cluster while solitary animals die scattered. Expected deaths are the same for both species by construction; only the clustering differs.
- **Model B, predation.** Per-capita hazard is a·P·g^(β−1)·v(g): detectability (β), dilution (1/g) and vigilance (v). The attack rate and predator recruitment are calibrated so the solitary species has a chosen predation share and predator equilibrium. Predator numbers respond to kills.
- **Model A, taphonomy.** For each death cluster there's a race between burial and scavenging. Floods and ash bury almost instantly. Scavenging per carcass slows in big piles (satiation σ > 0) or speeds up (σ < 0), and predator kills start partly eaten (×1–5 destruction rate). Buried carcasses are preserved with a habitat-dependent probability. Discovery of a site scales with its size via γ (γ = 0: a bonebed is no easier to find than one bone). We use expected specimens (exact averages over preservation and discovery), which removes most of the noise from rare fossilization.

**Outcome.** R = (expected fossils per death, gregarious) ÷ (expected fossils per death, solitary). R = 1 means no bias; R > 1 means gregarious species are overrepresented relative to how many of them died. Each parameter point gets 10 replicates, and its R is their geometric mean.

**Design.** Latin hypercube over 37 sampled parameters. Scenarios share the same base points and random streams (common random numbers), so each comparison is paired point by point. Runs: S1 = 500,000; S0, S2a–e, S3 and R1 = 50,000 each; Sobol = 71,680. Total ≈ 990,000, with 0 failed runs.

## 3. Results: the pre-registered verdict

![F2](figures/F2_logR_by_scenario.png)

| Scenario | Median R | 95% CI | R > 1.1 | R < 1 |
|---|---|---|---|---|
| S0 null (both solitary) | 1.000 | 1.000–1.000 | 0.2% | 50% |
| **S1 full model** | **1.282** | **1.279–1.284** | **84.3%** | **3.7%** |
| S2a no catastrophes | 1.163 | 1.158–1.168 | 71.8% | 1.1% |
| S2b no scavenger satiation | 1.223 | 1.216–1.230 | 83.5% | 0.3% |
| S2c no bonebed discovery bonus | 1.225 | 1.220–1.232 | 78.4% | 5.6% |
| S2d no group effect on predation | 1.052 | 1.049–1.056 | 36.7% | 22.6% |
| S2e all mechanisms off | 0.999 | 0.999–1.000 | 0.6% | 52.7% |
| S3 adversarial | 1.116 | 1.110–1.121 | 54.3% | 16.9% |

*Point-level R; the CI is a bootstrap over parameter points. Full table: `results/tables/descriptive.md`.*

**Validity check passed.** Only 0.2% of null points are flagged R > 1.1 (the limit was < 5%), so the threshold measures signal, not noise. The all-off scenario also comes back to R = 1, which means no artifact in the pipeline creates a bias by itself.

**Pre-registered criteria (PLAN.md §3):**
- The CI excludes 1 ✔
- R > 1.1 in ≥ 75% of points ✔ (84%)
- No single ablation removes more than half the effect ✘: S2d leaves 21%

→ **Partially replicates.**

**Effect sizes (S1).**

| Measure | Value |
|---|---|
| Paired Cohen's d of log fossils-per-death | 1.17 (large) |
| Chance the species is found at all, gregarious vs solitary | 52% vs 47% (ratio 1.11) |
| Predation share of non-catastrophe deaths, gregarious vs solitary | 4% vs 30% |
| Catastrophe share of deaths, gregarious vs solitary | 13% vs 11% |

## 4. What drives the effect

### Ablations: what produces the average effect

![F3](figures/F3_ablation_forest.png)

These are paired changes in log R relative to S1 on the same points (`results/tables/ablations.md`):

- **Predation effects (S2d): −0.19, 21% of the effect kept.** The dominant pathway. With β ≤ 1 plus dilution, a herd member's predation risk falls steeply with group size. Herd deaths therefore shift toward background and catastrophe causes, which fossilize better than partly eaten predator kills.
- **Catastrophes (S2a): −0.12, 61% kept.** They don't create a bias directly; they create the large clusters that satiation and discovery act on.
- **Satiation (S2b) and the discovery bonus (S2c): about −0.06 each, about 82% kept.** The discovery bonus is weak because a preserved cluster rarely holds more than one carcass.
- **Everything off (S2e): −0.30, 0% kept.** The full effect is accounted for.

### Sensitivity: what drives *variation* in the effect

![F4](figures/F4_sobol.png)

**Sobol indices.** A Saltelli design: 33 inputs, 35,840 points × 2 replicates (`results/tables/sobol.csv`). Habitat-specific burial and preservation enter as quantiles within the chosen habitat's range. Body mass, which no model uses, is a dummy input; its total-order index (ST = 0.05) is the noise floor. Inputs near that value can't be told apart from no effect.

| Input | First-order S1 | Total-order ST |
|---|---|---|
| Scavenger satiation σ | 0.19 | **0.50** |
| Group size | 0.10 | **0.30** |
| Habitat | ≈ 0 | 0.18 |
| Predation share | 0.08 | 0.14 |
| Preservation probability (habitat quantile) | 0.03 | 0.14 |
| Burial rate (habitat quantile) | 0.02 | 0.14 |
| Discovery scaling γ | 0.01 | 0.13 |
| Scavenging rate | 0.02 | 0.10 |
| Flood rate / lethality | ≈ 0 / 0.03 | 0.09 / 0.08 |
| *Dummy (noise floor)* | ≈ 0 | 0.05 |

Three readings:
1. **Satiation σ dominates.** On its own it explains about a fifth of the variance in log R, and through interactions about half.
2. **The first-order indices sum to only 0.42.** The model is strongly interactive. Group size, σ, habitat and the burial and preservation rates matter mostly *in combination*. Habitat has no main effect at all; it acts only by changing how fast carcasses are buried and preserved.
3. **Many predation details hardly matter** for the *size* of the effect once predation share is set: β (within 0–1), vigilance κ, the ambush probability and predator specialization all sit near the floor. The same goes for most catastrophe details. What matters is *that* herds are protected, not exactly how.


**Regression.** OLS on point-level log R with standardized predictors and HC3 errors; R² = 0.57 (`results/tables/regression.md`). The largest coefficients:
- scavenger satiation σ (+0.124)
- log group size (+0.089)
- predation share (+0.078)
- group size × σ interaction (+0.054)
- upland habitat (+0.051, vs floodplain)
- discovery γ (+0.038)
- predation scavenging multiplier (+0.032)

Spearman correlations rank them the same way: σ 0.51, predation share 0.39, group size 0.34. The detectability exponent β is negative (−0.12): the more visible groups are to predators, the smaller the bias.

**Why can satiation lead the sensitivity ranking while its ablation only removes 18%?** The two measure different things. The ablation fixes σ = 0, which is near the middle of its range [−0.3, 0.6], so on average it changes little. But across that range σ moves R from about 1.1 to 1.5 (F6). So σ is the biggest source of *uncertainty* about how large the effect is, while predation is the biggest source of the effect *existing* at all.

![F8](figures/F8_example_run.png)

![F5](figures/F5_groupsize_catastrophes.png)

![F6](figures/F6_satiation_discovery.png)

## 5. When it fails or reverses

![F7](figures/F7_regime_map.png)

**Regime map.** A depth-3 decision tree (`results/tables/regime_tree.txt`, 87.5% accuracy vs an 84% base rate) and F7 agree. The effect falls below R = 1.1 mostly where:
- clusters *attract* scavengers (σ < 0), **and**
- predators cause a small share of deaths (< ~20%), especially in upland habitats.

In the worst corner (σ < −0.15, predation share < 18%), only 20% of points clear 1.1.

**Adversarial scenario (S3).** With clusters attracting scavengers, upland habitat and few floods, median R = 1.12, and R < 1 at 17% of points. It *doesn't* reverse on average, because S3 left the predation pathway switched on.

**Groups that attract predators (robustness check R1, not part of the verdict).** The original range β ∈ [0, 1] meant grouping could never *raise* per-capita predation risk. That's a one-sided assumption. Widening it to β ∈ [0, 1.5] on the same 5,000 base points gives:

![F9](figures/F9_beta_robustness.png)

| β | Median R | R < 1 |
|---|---|---|
| 0–0.5 | 1.31 | 3% |
| 0.5–0.9 | 1.26 | 4% |
| 0.9–1.1 | 1.18 | 8% |
| 1.1–1.25 | 1.10 | 25% |
| 1.25–1.5 | 0.98 | 56% |

Overall: median R = 1.22, with R > 1.1 in 70% of points, which is below the 75% bar. Very large herds (g > 75) keep R = 1.23 even with β > 1, because their catastrophe clusters still swamp scavengers.

## 6. Limitations

1. **Parameter ranges are placeholders.** Phase 1, the literature pass, hasn't been done. Every range in `config/params.yaml` is marked TODO. The *direction* of the conclusions is probably robust, because they're shown across wide ranges and in ablations. The *magnitudes* (28%, 84%) are not.
2. **No independent cross-check yet.** The planned agent-based version (PLAN Phase 6) hasn't been built. The cohort model is covered by 79 unit tests, including null, limiting, conservation and analytic cases.
3. **Body mass is sampled but unused.** No model uses it yet. In the Sobol analysis it serves as a dummy input that marks the noise floor.
4. **R is per death, not per living individual.** It measures how well deaths are recorded, not abundance. The gregarious species also has a larger standing population (a median 1.47× the solitary twin's, because it loses fewer animals to predators; F8). That would push its *absolute* fossil count higher still, but R deliberately leaves this out.
5. **No collection or identification bias.** The models stop at "discovered". Museum practice, taxonomic lumping and sampling effort aren't modeled.
6. **Habitat is shared within a pair**, and each pair lives in only one habitat.
7. **Circularity in any empirical test.** Gregariousness in dinosaurs is often *inferred from* bonebeds, so comparing these predictions with the Paleobiology Database (the planned stretch goal) would be partly circular.

## 7. Conclusion

The idea survives, but in a narrower form than the original phrasing. In these models, gregarious species are overrepresented relative to their deaths across almost all of the parameter space. The median effect is moderate (+28%, Cohen's d 1.2). But it doesn't come mainly from the usual story about mass mortality preserving bonebeds. It comes mainly from herds being safer from predators, combined with predator kills fossilizing poorly. How large the effect is depends most on whether carcass piles overwhelm or attract scavengers.

The result weakens and can reverse if herds attract predators. It also weakens if clusters attract scavengers and predation is a minor cause of death. A fair one-line version: **"gregarious species are expected to be overrepresented if group living reduces per-capita predation risk and scavengers are satiated by carcass piles; without those conditions the bias is small or absent."**

---

## Reproduce

```bash
uv sync
uv run pytest                                   # 79 tests
uv run python scripts/run_sweep.py S0_null S1_full S2a_no_catastrophes S2b_no_satiation \
    S2c_no_discovery_bonus S2d_no_predation_effects S2e_all_off S3_adversarial R1_beta_wide
uv run python scripts/sobol.py run && uv run python scripts/sobol.py analyze
uv run python scripts/verdict.py                 # pre-registered verdict
uv run python scripts/robustness_beta.py         # beta > 1 check
uv run python scripts/analyze.py                 # tables -> results/tables/
uv run python scripts/make_figures.py            # figures -> figures/
```

Master seed 20261207. Every run (point, replicate) has a deterministic seed.
