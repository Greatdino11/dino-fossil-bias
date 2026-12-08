<!-- Paleobiology submission. Source of paper/manuscript.docx (scripts/export_docx.py). Every number here comes from the repository at the commit that contains this file. -->

# Does herd living bias the dinosaur fossil record? Simulation shows the answer depends on mass death and on what is counted

Anmol Deepak<sup>1*</sup>

<sup>1</sup> Independent researcher, Coppell, Texas 75019, U.S.A. E-mail: anmoldeepak.cs@gmail.com

\* Corresponding author

RRH: *Herd living and fossil-record bias*

LRH: Anmol Deepak

<!-- pagebreak -->

**Non-technical Summary**

Many dinosaurs, including duck-billed and horned dinosaurs, are known from bonebeds: deposits that hold the bones of many animals of one species that died together. It seems natural to expect that species that lived in herds should therefore be more common among fossils than species that lived alone. We tested this idea with computer simulations. Each simulation pairs a herd-living species with an otherwise identical solitary one and follows every death through burial, preservation and discovery by paleontologists. If each carcass has its own chance of becoming a fossil, herd-living species leave only about 12% more fossils per death, and not consistently. If animals buried together are preserved or lost together, as bonebeds suggest, herd-living species leave two to four times as many fossil skeletons per death, but no more fossil sites. This large effect depends almost entirely on herds dying together in floods, droughts and other disasters. Whether herd-living dinosaurs appear common therefore depends on whether one counts skeletons or sites, and studies should say which they count.

**Abstract**

A plausible expectation is that gregarious animals should be overrepresented in the fossil record, because group deaths produce concentrated, quickly buried and easily found accumulations. We tested this with two independently built stochastic models of matched species pairs: a gregarious species (group size 5–500) and an otherwise identical solitary twin, subject to predation, catastrophic mass mortality and taphonomy, with parameter ranges from the literature. Across 50,000 parameter points (500,000 runs), judged against criteria fixed before the main sweep, gregarious species leave a median of 12% more fossils per death (95% CI 11.9–12.3%). The edge exceeds 10% at only 55% of points, reverses at 16%, and depends on lower per-capita predation in groups and on scavenger satiation at carcass piles. Constraining satiation with field evidence raises it to 16% without changing that picture. If carcasses buried together share one fate, as mass-death bonebeds suggest, the specimen bias reaches 2.6–3.7× per death within evidence-based ranges, but it then rests almost entirely on catastrophic mass death: without catastrophes, 4–11% of it remains. The bias in the number of localities is then absent (0.95–0.99×). An agent-based implementation reproduces each result. Gregarious taxa are therefore overrepresented only conditionally, and in specimen counts rather than locality counts, so studies of abundance should state their counting unit.

<!-- pagebreak -->

## Introduction

Many dinosaur taxa are known from monodominant bonebeds, and such accumulations are a principal line of evidence for gregarious behavior (e.g., Eberth and Getty 2005; Eberth et al. 2010). Bonebeds in the Cretaceous of Alberta form mostly through floods and other events that kill or concentrate many animals at once (Eberth 2015). A natural corollary is that gregarious species should be *overrepresented* in the fossil record relative to solitary species. To our knowledge this has not been tested quantitatively, although related concerns are well established. Death assemblages can depart systematically from the living communities they sample (Kidwell and Flessa 1995), and assemblages dominated by one taxon need not record gregariousness at all: an extant gregarious rodent dominates an attritional cave accumulation built up over many separate events (Mayer et al. 2018). The reasoning for overrepresentation is nonetheless intuitive. Animals that die together in floods or droughts are buried together, carcass piles overwhelm scavengers, and large accumulations are easier to find. Herd members may also die less often from predators, whose kills are scattered and heavily processed.

If this bias exists and is large, it matters for studies of dinosaur abundance, community structure and behavior. It would inflate the apparent abundance of gregarious taxa, and through them, inferences about ecosystem composition. It would also partly undercut the use of bonebed frequency as evidence for gregariousness. But the reasoning has several steps, and each depends on quantities that are uncertain for Mesozoic ecosystems: how strongly group living protects against predators, how often catastrophes strike, whether scavengers are satiated by piles or attracted to them, how preservation varies within a site, and how site richness affects discovery.

Here we test the idea quantitatively. We ask three questions: (1) across plausible parameter values, are gregarious species overrepresented, and by how much? (2) Which mechanisms carry the effect, and where does it fail or reverse? (3) Does the answer depend on how the fossil record is counted?

We built two independently implemented simulation models and fixed the outcome criteria in a written analysis plan before the main sweep. We then narrowed the three most influential unknowns with field and literature evidence, and report which analyses were planned and which were added after seeing results.

## Methods

### Design

Each simulation is a matched pair (Fig. 1). A gregarious species (group size *g* = 5–500) and a solitary twin (*g* = 1) are identical in every other respect. They share the same catastrophe draws, and each has its own predator population with identical traits. Each pair runs for 200 years after a 50-year burn-in, and every carcass passes through the same taphonomic pipeline.

The outcome is the ratio of fossils per death,

$$R = \frac{\mathbb{E}[F_\mathrm{G}]/D_\mathrm{G}}{\mathbb{E}[F_\mathrm{S}]/D_\mathrm{S}}, \tag{1}$$

where *F* is the number of fossil specimens recovered, *D* is the number of deaths over the recorded period, the subscripts G and S denote the gregarious and solitary species, and $\mathbb{E}$ is the expectation over preservation and discovery given the burial history. *R* = 1 means no bias. *R* is a ratio *per death*, so it measures how well each species' deaths are recorded, independent of population size; we report raw counts separately. We use *expected* specimens, exact averages over preservation and discovery given the burial history, which removes most of the noise from rare fossilization. Each parameter point has ten replicates, and its *R* is their geometric mean. Points are drawn by Latin hypercube sampling over 33 inputs (Supplementary Table 1). Scenarios share base points and random streams (common random numbers), so every comparison between scenarios is paired point by point. Shares of points (e.g., "*R* > 1.1 at 55% of points") describe how much of the plausible parameter space shows an effect. They are not probabilities over real taxa, because the parameter ranges are sampled uniformly rather than weighted by how common each combination was in the Mesozoic. Bootstrap confidence intervals over points likewise measure the precision of the median across that space, not uncertainty about the world.

### Cohort Model

The primary model has three components.

***Catastrophes.*** Floods, droughts, ashfalls and disease arrive as Poisson events, each with a footprint (the share of the landscape it covers) and a lethality. An event strikes whole groups, so a herd dies together in one cluster while solitary animals die scattered. The expected number of catastrophe deaths is the same for both species; only their clustering differs.

***Predation.*** The per-capita predation hazard is

$$h(g) = a\,P\,g^{\beta-1}\,v(g), \qquad v(g) = \frac{1}{1+\kappa(g-1)}, \tag{2}$$

where *P* is predator number, β is detectability (β < 1: groups are less than proportionally easier to find), the $1/g$ factor in $g^{\beta-1} = g^{\beta}/g$ is dilution, and $v(g)$ is vigilance, with strength κ. Some attacks kill several animals at once. The attack rate *a* and predator recruitment are calibrated so that predation causes a chosen share of the solitary species' deaths at a chosen predator equilibrium. Predator numbers then respond to kills.

***Taphonomy.*** Each death cluster of *k* carcasses faces a race between burial and destruction. Flood and ash victims are buried almost at once. Other carcasses are buried at a habitat-dependent rate. Per-carcass destruction scales as $k^{-\sigma}$: piles satiate scavengers when σ > 0 and attract them when σ < 0. Predator kills start partly consumed. A buried carcass is preserved with probability *p*. A site holding *n* preserved carcasses is discovered with probability

$$\Pr(\text{discovered} \mid n) = 1-(1-d)^{n^{\gamma}}, \tag{3}$$

where *d* is the discovery probability of a site holding one carcass. Thus γ = 0 means a site is no easier to find for holding more skeletons, and γ = 1 means each skeleton is an independent chance of discovery.

***Shared Site Fate.*** In the main sweep, carcasses at a site are preserved independently. In a sensitivity analysis we let them share a fate. The number preserved at a site with *b* buried carcasses is beta-binomial with mean *bp* and intra-site correlation ρ (ρ = 0: independent; ρ = 1: all or nothing). Shared fate leaves the expected number of preserved carcasses unchanged and changes only how they are spread across sites. We therefore also record the expected number of discovered *sites*, an occurrence count comparable to locality-based databases.

### Agent-Based Model

To test whether results depend on the cohort model's simplifications, we wrote a second, independent implementation (described in full in the ODD protocol, Supplementary Text 1). It reads the same parameter rows but replaces each shortcut with an explicit process:
- a monthly time step;
- persistent herds that split above 2*g* and merge below *g*/2, with calves joining their mother's herd;
- catastrophes covering contiguous blocks of a 20 × 20 landscape;
- discrete predator attacks on herds;
- carcass piles tracked month by month, with satiation set by the pile's *current* size;
- floods and ashfalls that also bury carcasses already lying in their footprint.

The two models share only parameter definitions, the predation calibration and the closed-form expected yield of a buried site. We ran it on 200 random points from the shared base sample.

### Parameter Ranges

Ranges were taken from the literature where possible and are listed with sources in Supplementary Table 1. Modern East African savanna mammals and elk–wolf systems stand in where dinosaur data do not exist. Key choices:
- **Carcass destruction** is slow (0.2–10 per year). Bones become unrecognizable after 10–15 years of weathering (Behrensmeyer 1978), and theropod tooth marks are uncommon in most Mesozoic assemblages (Hone and Rauhut 2010; but see Drumheller et al. 2020).
- **Predation share** is 5–40% of deaths, because large prey are mostly food-limited (Sinclair et al. 2003).
- **Detectability β** is 0–1.5, because elk–wolf studies disagree on whether larger groups face more or less risk (Hebblewhite and Pletscher 2002; Creel and Winnie 2005).
- **Background mortality** of 0.08–0.3 per year follows *Maiasaura* survivorship (Woodward et al. 2015).
- **Floodplain burial** within months to a few years follows Gifford and Behrensmeyer (1977).

Three parameters have no direct measurement and were swept widely: satiation σ (−0.3 to 0.6), the discovery exponent γ (0–1) and the intra-site correlation ρ (0, 0.5, 1). We narrow them with indirect evidence in the Results.

### Pre-specified Criteria

Before the main sweep we fixed the criteria for the claim that gregarious species are "systematically overrepresented":
1. The 95% bootstrap CI of the median *R* across points excludes 1.
2. *R* > 1.1 in at least 75% of points.
3. No single mechanism carries the effect: switching off any one (catastrophes, satiation, the discovery bonus, or the group effect on predation) leaves at least 50% of the median log *R*.

We also required a validity check: in the null scenario (both species solitary), fewer than 5% of points may show *R* > 1.1. The claim *replicates* if all criteria pass, *partially replicates* if the CI excludes 1 but criterion 2 or 3 fails, and *does not replicate* otherwise.

The thresholds are conventions, not natural constants. A 10% difference per death is roughly the smallest bias that would noticeably shift relative abundances in a fauna. Requiring it at three-quarters of plausible parameter space, and requiring that no single mechanism carry most of it, is our reading of "systematic": a bias that holds across conditions rather than in a particular regime. We report the full distributions so that readers can apply other thresholds.

***Analysis History.*** The plan (PLAN.md in the repository) was written before any sweep, but it was not deposited with a third party, so we call the criteria pre-specified rather than formally pre-registered. A first sweep used placeholder parameter ranges. We then replaced every range with a literature-based one before the main sweep reported here, without changing the criteria; the first sweep's results are archived in the repository and summarized in its REPORT.md. Four analyses were added after the main results were known and should be read as exploratory: the raw-count ratio, the evidence-based narrowing of σ, the shared-site-fate scenarios, and the evidence-based narrowing of ρ and γ. Narrowing σ, ρ and γ uses subsets of existing runs rather than new parameter choices, and we report results across the full swept ranges alongside every narrowed one.

### Sensitivity Analysis

We computed Sobol indices from a Saltelli design (35,840 points × two replicates) using SALib. An unused dummy input (body mass) gives the noise floor. We also fitted an OLS regression of point-level log *R* on standardized inputs with HC3 errors, and a depth-3 decision tree to map regimes where *R* < 1.1.

### Runs

The full model (S1) has 50,000 points; the null, each ablation, an adversarial scenario and a robustness check have 5000 points each; all with ten replicates. With the Sobol design this makes 971,680 runs. The shared-site-fate scenarios and their ablations add 550,000 runs, and the agent-based model adds 24,000. No run failed.

## Results

### The Per-Death Bias Is Real but Modest

In the full model, the median *R* is 1.121 (95% CI 1.119–1.123; Table 1, Fig. 2). The null scenario returns *R* = 1.000 with no point above 1.1, and switching off all four mechanisms also returns 1.000, so the pipeline creates no bias by itself. The bias is clearly nonzero, but it exceeds 10% at only 55% of points and reverses (*R* < 1) at 16%. Criterion 2 fails.

**Table 1.** Point-level results by scenario (cohort model).

| Scenario | Points | Median *R* (95% CI) | *R* > 1.1 | *R* < 1 | Effect kept |
|---|---|---|---|---|---|
| Null (both solitary) | 5000 | 1.000 (1.000–1.000) | 0% | 50% | — |
| **Full model** | 50,000 | **1.121 (1.119–1.123)** | **55%** | **16%** | — |
| No catastrophes | 5000 | 1.052 | 29% | 15% | 45% |
| No scavenger satiation | 5000 | 1.086 | 45% | 13% | 74% |
| No discovery bonus | 5000 | 1.086 | 46% | 20% | 74% |
| No group effect on predation | 5000 | 1.039 | 34% | 25% | **34%** |
| All mechanisms off | 5000 | 1.000 | 0% | 50% | 0% |
| Adversarial | 5000 | 1.018 | 20% | 41% | — |

*"Effect kept" is the ablated median log R over the full model's, on the same points.*

### Two Mechanisms Carry It

Removing the group effect on predation leaves 34% of the median effect, and removing catastrophes leaves 45% (Table 1, Fig. 3). Criterion 3 therefore fails as well. Herd members die from predators far less often than their solitary twins (8.6% vs. 22% of deaths), and predator kills fossilize poorly. Catastrophes create large clusters that satiate scavengers and are easy to find. Satiation and the discovery bonus each account for about a quarter of the effect.

Variation in the effect is driven mainly by scavenger satiation σ (Sobol total-order index 0.51) and group size (0.32), followed by habitat, the destruction rate and β (Supplementary Fig. 1). The model is strongly interactive: first-order indices sum to only 0.39.

The bias fails in identifiable regimes (Supplementary Fig. 2). Where carcass piles attract scavengers (σ < 0) and predation causes under 19% of deaths, median *R* = 1.01 and 42% of points reverse. Where groups attract predators more than proportionally (β > 1.25), median *R* = 1.01 and 47% of points reverse. The bias is strongest where σ > 0.3, groups exceed 50 animals and β < 1 (median *R* = 1.46; 94% of points above 1.1). It grows with group size and catastrophe rate (Supplementary Fig. 3) and with satiation and the discovery exponent (Supplementary Fig. 4), and declines as β rises (Supplementary Fig. 5). Supplementary Figure 6 shows a single example run.

### Field Evidence on Satiation Strengthens the Effect but Does Not Change the Verdict

Because σ dominates the variance, we narrowed it with field evidence (an exploratory analysis). At Mara River mass drownings, which average about 1400 carcasses per event (Subalusky et al. 2017), avian scavengers per carcass were almost two orders of magnitude fewer than at single carcasses on land (Handler et al. 2021), and they consumed only about 5–9% of soft tissue. That implies strong satiation of the scavenger share of destruction ($\sigma_\mathrm{scav}$ ≈ 0.3–0.8). Experimental mass mortalities show that soft-tissue decomposition can *accelerate* with carcass biomass when insects dominate (Mason et al. 2026). But insects do not destroy bone, and weathering, which cannot be satiated, dilutes the scavenger effect on bone. We therefore take σ ∈ [0, 0.4] as evidence-based.

Because σ was sampled uniformly and independently, the points in that range are an exact sample of the narrower space. There, the median *R* is 1.159 (CI 1.156–1.162), with *R* > 1.1 at 65% and *R* < 1 at 8% of points. Removing catastrophes leaves 35% of the effect. The verdict stays *partially replicates* under every σ range we considered (Supplementary Table 2).

### Raw Counts Are Larger but Depend on Additive Predation

*R* measures fossils per death. Because the gregarious species loses fewer animals to predators, it also holds a larger population (median 1.23×). Its raw fossil count is therefore a median 1.26× the solitary twin's (1.30× with σ constrained), clearing 1.1 at 74–80% of points. But 42% of that effect comes simply from more deaths, and without the group effect on predation only 16% of it remains. This result assumes predation is additive. For large herbivores, which are mostly food-limited (Sinclair et al. 2003), predation may be partly compensatory, in which case the raw-count ratio shrinks toward *R*. We treat it as an upper bound.

### The Agent-Based Model Reproduces the Cohort Results

On 200 shared points the agent-based model gives a median *R* of 1.147 (CI 1.104–1.202) against the cohort model's 1.149 (1.109–1.183) (Fig. 4). Point-level log *R* correlates at *r* = 0.96 (Spearman 0.97), and the two models place a point on the same side of 1.1 in 94% of cases. The ablations agree within 0–9 percentage points (catastrophes 37% vs. 37% kept; satiation 76% vs. 67%; predation 25% vs. 26%). Satiation contributes slightly less in the agent-based model, as expected when a pile loses protection as it is eaten down.

### Shared Site Fate: The Counting Unit Decides the Answer

This and the following two sections are exploratory. If carcasses buried together are preserved together, two things happen at once (Table 2, Fig. 5). The same expected number of preserved skeletons is concentrated into fewer, richer sites. Rich sites are easier to find, so more specimens are recovered, but fewer sites survive.

**Table 2.** Median gregarious ÷ solitary ratios by counting unit and intra-site correlation ρ (5000 points).

| | ρ = 0 | ρ = 0.5 | ρ = 1 |
|---|---|---|---|
| Specimens per death (*R*) | 1.12 | 1.59 | 1.88 |
| Total specimens | 1.26 | 1.76 | 2.08 |
| Sites per death | 1.06 | 0.94 | 0.89 |
| Total sites | 1.19 | 1.01 | 0.96 |

The specimen gain runs through the discovery exponent γ. With γ = 0, shared fate cannot change expected specimens at all (an exact identity). At γ = 0.7–1, *R* rises from 1.15 (ρ = 0) to 4.39 (ρ = 1). The agent-based model confirms the pattern. At ρ = 1 it gives 2.07 specimens per death (cohort 1.93; *r* = 0.99) and 0.87 sites per death (cohort 0.88; *r* = 0.95).

### Evidence on ρ and γ

Neither ρ nor γ has been measured. Indirect evidence nevertheless bounds both.

***Intra-site Correlation ρ.*** Preservation in fluvial settings is controlled by the depositional environment (Behrensmeyer 1988), which carcasses buried in one event share. Mass-death bonebeds such as Hilda, which records probably thousands of *Centrosaurus* drowned in a flood (Eberth et al. 2010), are hard to produce with independent preservation. With *p* = 0.002–0.05, a group of 500 buried together would leave only about 1–25 preserved individuals. In Dinosaur Provincial Park, 13 of about 20 ceratopsian bonebeds lie in the lowest 10 m of the formation (Eberth and Getty 2005), so preservation is correlated by horizon. Disarticulation and hydraulic sorting in bonebeds argue against a literal ρ = 1. We take ρ ∈ [0.5, 1].

***Discovery Exponent γ.*** Sites are usually found from weathered bone fragments on the slope, traced uphill to the bed, so a richer bed is likelier to be noticed. That rules out γ ≈ 0. The Royle–Nichols detection model (Royle and Nichols 2003), standard in ecology, is our formula with γ = 1. A lower bound of about 0.5 follows from outcrop geometry: an eroding face cuts a spread-out bonebed of *n* carcasses along a line, exposing bone roughly in proportion to √*n*. We take γ ∈ [0.5, 1].

On these ranges (γ 0.5–1 with σ 0–0.4; 1094 points), gregarious species leave 2.63× (ρ = 0.5) to 3.69× (ρ = 1) more specimens per death, with *R* > 1.1 at 97–99% of points (Table 3). In sites per death they show no bias (0.99 and 0.95). If γ were below 0.5, the specimen bias would fall to about 1.3–1.4×.

### Under Shared Site Fate, the Bias Is a Mass-Death Effect

To apply the full criteria under shared site fate, we reran the null and the ablations at ρ = 0.5 and 1 (Table 3). The null check passes in every case. But the mechanisms swap. Predation and satiation, central with independent preservation, now matter little: 82–93% of the effect remains without either. Almost all of it comes from catastrophes together with the discovery bonus. Without catastrophes, only 4–11% remains; without the discovery bonus, 9–18%. The verdict therefore stays *partially replicates*, now because the effect depends on a single mechanism (Fig. 6). The agent-based model confirms this at ρ = 1 on its 200 points (Supplementary Table 3). Its null gives *R* = 1.000. Without catastrophes it keeps 7% of the effect (cohort 8%); without satiation, 85% (cohort 80%); and without the group effect on predation, 82% (cohort 90%). Point-level correlations between the models are *r* = 0.86–0.99.

**Table 3.** Pre-specified criteria under shared site fate, specimens per death.

| | ρ = 0.5, all | ρ = 0.5, evidence | ρ = 1, all | ρ = 1, evidence |
|---|---|---|---|---|
| Median *R* (95% CI) | 1.59 (1.56–1.62) | 2.63 (2.43–2.80) | 1.88 (1.83–1.94) | 3.69 (3.43–4.00) |
| *R* > 1.1 | 86% | 97% | 89% | 99% |
| Null points with *R* > 1.1 | 0.08% | 0% | 0.04% | 0% |
| Effect kept, no catastrophes | 11% | 6% | 8% | 4% |
| Effect kept, no discovery bonus | 18% | 12% | 13% | 9% |
| Effect kept, no satiation | 84% | 82% | 87% | 85% |
| Effect kept, no predation effect | 82% | 91% | 85% | 93% |
| Verdict | partial | partial | partial | partial |

*"Evidence": γ 0.5–1 and σ 0–0.4.*

## Discussion

### Gregarious Taxa Are Not Systematically Overrepresented

Under no combination of assumptions we examined does the bias meet the criteria for "systematic" overrepresentation. With independent preservation, the bias per death is small (12–16%), inconsistent across plausible parameters, and carried by two mechanisms: protection from predators and satiation of scavengers by catastrophe piles. Under the shared site fate that bonebeds suggest, the specimen bias becomes large and nearly universal, but only because herds die together in catastrophes and richer sites are found more often. In both cases the bias is a consequence of specific mechanisms rather than of group living as such. A gregarious taxon that rarely suffers mass mortality, or whose sites are no easier to find, is not expected to be overrepresented.

### How Strict Is "Systematic"?

Our criteria treat a bias that depends on one mechanism as not systematic. A reader could reasonably take a different view: if most gregarious dinosaurs did suffer recurrent mass mortality, a bias that requires mass mortality would still apply to most of them. Our results do not rule that out. They show that the size of any bias is set by how often herds die together and by how bonebeds preserve and are found, not by group living itself. Whether the bias is general for dinosaurs therefore becomes an empirical question about the frequency of mass mortality and about bonebed taphonomy, which the fossil record can address directly.

### Specimens and Localities Give Different Answers

The most general result is that the direction of the bias depends on the counting unit. Shared site fate concentrates the same expected number of preserved animals into fewer, richer sites. Specimen counts and site counts then diverge. Under evidence-based ranges, gregarious taxa are overrepresented 2.6–3.7× per death in specimens but not in localities (0.95–0.99× per death; 1.04–1.09× in total sites). Many large-scale analyses of the dinosaur record count occurrences, which are close to localities, while museum collections and bonebed studies count specimens or minimum numbers of individuals. These two kinds of study could reach opposite conclusions about the abundance of gregarious taxa from the same record. We suggest that any abundance comparison involving gregarious taxa should state its counting unit, and where possible report both.

This divergence also makes a quantitative prediction that can be tested without knowing how many animals died. The ratio of individuals per discovered locality, gregarious ÷ solitary, equals the specimen ratio divided by the site ratio, so deaths cancel:

$$\frac{\mathbb{E}[F_\mathrm{G}]/\mathbb{E}[L_\mathrm{G}]}{\mathbb{E}[F_\mathrm{S}]/\mathbb{E}[L_\mathrm{S}]} = \frac{R}{R_\mathrm{sites}}, \tag{4}$$

where *L* is the number of discovered sites (localities) and $R_\mathrm{sites}$ is the ratio of discovered sites per death, defined as in equation (1). It is therefore a direct diagnostic of shared site fate. With independent preservation the model predicts a median of 1.02 (interquartile range 1.00–1.07). At ρ = 0.5 it predicts 1.83 (1.29–3.55), and at ρ = 1, 2.40 (1.47–5.48). Within the evidence-based ranges of σ and γ, these become 1.02, 2.70 and 3.95. If herding taxa show about the same number of individuals per locality as solitary taxa from the same formation, preservation is close to independent and the large specimen bias does not apply. A ratio of 2–4 would support shared site fate.

The test needs minimum numbers of individuals (MNI) per locality, not specimen counts. A pilot with Paleobiology Database occurrences from five Late Cretaceous North American formations showed that this distinction matters. Bonebeds there are mostly recorded as element counts (up to 10,000 per site), while skeletons are recorded as individuals. The resulting ratios range from about 1 to about 20 depending on the unit, and neither unit is interpretable. A compilation of MNI from the primary literature for a single well-documented unit, such as the Dinosaur Park Formation with its numbered bonebed record (Eberth and Getty 2005), would allow the test. Because taxa classed as gregarious are partly recognized by their bonebeds, such a test can reject independent preservation more convincingly than it can confirm a particular ρ.

### The Decisive Unknowns Are Taphonomic

The model's sensitivity is dominated by taphonomic quantities with no direct measurement: scavenger satiation of *bone* destruction, the correlation of preservation within a site, and how discovery scales with site richness. Behavior and ecology (group size, predation) matter, but they set the size of the effect less than these three. Two field measurements would constrain the model most: (1) the preserved minimum number of individuals in bonebeds relative to the number of animals buried, which bounds ρ; and (2) the probability that a prospecting survey finds a bed as a function of its bone content, which bounds γ.

### Limitations

Most parameter ranges come from modern analogues, chiefly East African mammals and elk–wolf systems. Several anchors rest on secondary reports and are used only qualitatively. Both models treat predation as additive, which matters for raw counts but barely for *R*. They do not model compensatory predation, the density-dependent costs of grouping, disease transmission within herds, or collection and identification biases after discovery. Habitat is shared within a pair. The γ lower bound rests on a geometric argument rather than a measurement, and the evidence-based ranges for σ, ρ and γ were chosen after the sweeps had been run, although from external evidence. Preservation probability and discovery probability do not depend on body size or skeletal completeness, which is known to bias the Dinosaur Park Formation record against small taxa (Brown et al. 2013); because both species of a pair have the same body size, this mainly affects how results transfer across taxa of different sizes. The agent-based model was run on 200 points rather than the full sweep, and it shares parameter definitions with the cohort model, so it tests model structure rather than parameter choices.

## Conclusions

1. With independent preservation and literature-based ranges, gregarious species leave a median of 12% more fossils per death (16% with field-constrained scavenger satiation). The effect is clear but inconsistent, and it rests on predator protection and catastrophe-driven scavenger satiation.
2. In raw counts the bias may reach about 30%, but only if herd living raises population size through additive predation.
3. If carcasses buried together share their fate, as bonebeds suggest, the specimen bias reaches 2.6–3.7× per death within evidence-based ranges, while the locality bias disappears. This large bias is a mass-death effect that also requires richer sites to be easier to find.
4. Gregarious taxa are therefore overrepresented only conditionally, and only in specimen counts. Studies of abundance should state whether they count specimens or localities.

## Acknowledgments

I thank the contributors to the Paleobiology Database for the occurrence data used in the pilot analysis. Model code, simulation analyses and drafts of this manuscript were produced with the assistance of the generative AI system Claude Opus 5.5 (Anthropic), used through Claude Code in December 2026. It wrote and ran the simulation and analysis code, searched and summarized the literature, and drafted the text and figures, under the author's direction. The author designed the study questions, reviewed all analyses, checked the cited sources and takes full responsibility for the content. All code and results are public (see Data Availability Statement), so every result can be checked and reproduced.

## Author Contributions

A. D. conceived the study, directed and checked the modeling and analyses, and wrote the manuscript.

## Competing Interests

The author declares none.

## Data Availability Statement

All code, configuration, tests, analysis scripts and point-level results are available from GitHub (https://github.com/Greatdino11/dino-fossil-bias) and archived in Zenodo: https://doi.org/10.5281/zenodo.24963781 (version 1.0.0). Every table and figure can be regenerated with the commands listed in the repository's REPORT.md ("Reproduce"). Occurrence data for the pilot analysis in the Discussion were downloaded from the Paleobiology Database (https://paleobiodb.org; CC BY 4.0) on 7 December 2026; the full query (taxa, formations and parameters) is given in scripts/pbdb_pilot.py. Supplementary material: Supplementary Tables 1–3 (parameter ranges and sources; verdicts under alternative σ ranges; agent-based check of the shared-site-fate ablations), Supplementary Text 1 (ODD protocol for the agent-based model) and Supplementary Figures 1–6.

## Literature Cited

**Behrensmeyer, A. K.** 1978. Taphonomic and ecologic information from bone weathering. *Paleobiology* **4**:150–162.

**Behrensmeyer, A. K.** 1988. Vertebrate preservation in fluvial channels. *Palaeogeography, Palaeoclimatology, Palaeoecology* **63**:183–199.

**Brown, C. M., D. C. Evans, N. E. Campione, L. J. O'Brien, and D. A. Eberth.** 2013. Evidence for taphonomic size bias in the Dinosaur Park Formation (Campanian, Alberta), a model Mesozoic terrestrial alluvial-paralic system. *Palaeogeography, Palaeoclimatology, Palaeoecology* **372**:108–122.

**Creel, S., and J. A. Winnie.** 2005. Responses of elk herd size to fine-scale spatial and temporal variation in the risk of predation by wolves. *Animal Behaviour* **69**:1181–1189.

**Drumheller, S. K., J. B. McHugh, M. Kane, A. Riedel, and D. C. D'Amore.** 2020. High frequencies of theropod bite marks provide evidence for feeding, scavenging, and possible cannibalism in a stressed Late Jurassic ecosystem. *PLoS ONE* **15**:e0233115.

**Eberth, D. A.** 2015. Origins of dinosaur bonebeds in the Cretaceous of Alberta, Canada. *Canadian Journal of Earth Sciences* **52**:655–681.

**Eberth, D. A., and M. A. Getty.** 2005. Ceratopsian bonebeds: occurrence, origins, and significance. Pp. 501–536 *in* P. J. Currie and E. B. Koppelhus, eds. Dinosaur Provincial Park: a spectacular ancient ecosystem revealed. Indiana University Press, Bloomington.

**Eberth, D. A., D. B. Brinkman, and V. Barkas.** 2010. A centrosaurine mega-bonebed from the Upper Cretaceous of southern Alberta: implications for behavior and death events. Pp. 495–508 *in* M. J. Ryan, B. J. Chinnery-Allgeier, and D. A. Eberth, eds. New perspectives on horned dinosaurs: the Royal Tyrrell Museum ceratopsian symposium. Indiana University Press, Bloomington.

**Gifford, D. P., and A. K. Behrensmeyer.** 1977. Observed formation and burial of a recent human occupation site in Kenya. *Quaternary Research* **8**:245–266.

**Handler, K. S., A. L. Subalusky, C. J. Kendall, C. L. Dutton, E. J. Rosi, and D. M. Post.** 2021. Temporal resource partitioning of wildebeest carcasses by scavengers after riverine mass mortality events. *Ecosphere* **12**:e03326.

**Hebblewhite, M., and D. H. Pletscher.** 2002. Effects of elk group size on predation by wolves. *Canadian Journal of Zoology* **80**:800–809.

**Hone, D. W. E., and O. W. M. Rauhut.** 2010. Feeding behaviour and bone utilization by theropod dinosaurs. *Lethaia* **43**:232–244.

**Kidwell, S. M., and K. W. Flessa.** 1995. The quality of the fossil record: populations, species, and communities. *Annual Review of Ecology and Systematics* **26**:269–299.

**Mason, D. S., B. T. Barton, C. J. Speights, A. K. Jones, J. K. Tomberlin, and M. A. Lashley.** 2026. Vultures stabilize carrion decomposition rates during mass mortality events. *Ecology* **107**:e70560.

**Mayer, E. L., L. Kerber, A. M. Ribeiro, and A. Hubbe.** 2018. The dominance of an extant gregarious taxon in an attritional accumulation: taphonomy and palaeoecological implications. *Palaeogeography, Palaeoclimatology, Palaeoecology* **505**:73–85.

**Royle, J. A., and J. D. Nichols.** 2003. Estimating abundance from repeated presence–absence data or point counts. *Ecology* **84**:777–790.

**Sinclair, A. R. E., S. Mduma, and J. S. Brashares.** 2003. Patterns of predation in a diverse predator–prey system. *Nature* **425**:288–290.

**Subalusky, A. L., C. L. Dutton, E. J. Rosi, and D. M. Post.** 2017. Annual mass drownings of the Serengeti wildebeest migration influence nutrient cycling and storage in the Mara River. *Proceedings of the National Academy of Sciences USA* **114**:7647–7652.

**Woodward, H. N., E. A. Freedman Fowler, J. O. Farlow, and J. R. Horner.** 2015. *Maiasaura*, a model organism for extinct vertebrate population biology: a large sample statistical assessment of growth dynamics and survivorship. *Paleobiology* **41**:503–527.

<!-- pagebreak -->

## Figure Captions

**Figure 1.** Model design. Each simulation pairs a gregarious species with an otherwise identical solitary twin. Deaths from catastrophes, predation and background mortality pass through burial, destruction, preservation and discovery. The outcome *R* compares expected fossils per death between the two. Models A–C, the taphonomy, predation and stressor (catastrophe) submodels; *g*, group size; σ, scavenger satiation; γ, discovery exponent; β, detectability; *P*, predator number; *a*, attack rate; *v*(*g*), vigilance.

**Figure 2.** Distribution of point-level *R* by scenario (log scale). Each distribution is over parameter points; dots and labels give medians. Vertical line, *R* = 1 (no bias). Scenario codes: S0, null (both species solitary); S1, full model; S2a–S2e, ablations (one mechanism, or all four, switched off); S3, adversarial; R1, robustness check in which groups only protect (β ≤ 1).

**Figure 3.** Ablations. Paired change in log *R* relative to the full model on the same parameter points, with 95% bootstrap CIs, and the share of the median effect each ablation keeps (relative to S1). Scenario codes as in Figure 2.

**Figure 4.** Agent-based versus cohort model. Point-level *R* at 200 shared parameter points (ten replicates each); dotted line, perfect agreement.

**Figure 5.** Shared site fate and the counting unit. Median gregarious ÷ solitary ratio of specimens per death (blue) and discovered sites per death (orange) as intra-site preservation correlation ρ increases; shading, 95% bootstrap CI over 5000 points.

**Figure 6.** Which mechanisms carry the bias. Share of the median effect kept when one mechanism is switched off, with independent preservation (ρ = 0) and all-or-nothing sites (ρ = 1). Filled markers, cohort model (5000 points); open markers, agent-based model (200 points; not run for the discovery-bonus ablation). Dashed line, the pre-specified 50% threshold. Under shared site fate the bias depends almost entirely on catastrophes.
