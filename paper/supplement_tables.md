# Supplementary tables

## Supplementary Table 1. Parameter ranges and sources

All inputs are sampled independently by Latin hypercube. "ASSUMPTION" marks ranges with no direct empirical anchor, with the reasoning given. Scenario overrides are in `config/scenarios.yaml`.

| Parameter | Distribution | Range | Source or reasoning |
|---|---|---|---|
| `species.group_size` | loguniform | 5–500 | Monodominant bonebed MNIs span ~8 (Spring Creek hadrosaurs, Wapiti Fm) to 27 (Pipestone Creek Pachyrhinosaurus) to high hundreds/thousands (Hilda Centrosaurus mega-bonebed, Eberth et al.). Upper bound 500: the thousands-scale sites may be aggregations of several herds. |
| `species.body_mass_kg` | loguniform | 50–10000 | UNUSED by the models; kept as a dummy input for the Sobol noise floor. |
| `species.equilibrium_population` | loguniform | 500–20000 | ASSUMPTION: a basin-scale population; Damuth-style density estimates for multi-tonne animals (cf. Marshall et al. 2021) are uncertain by >2 orders of magnitude. R is per death, so this mainly sets stochasticity. |
| `species.background_mortality` | uniform | 0.08–0.3 | Woodward et al. 2015: Maiasaura mortality ~90% in the first year, ~12.7% per year from ages ~2–8, ~44% after skeletal maturity. Range spans a population-average annual rate. |
| `predation.predation_share` | uniform | 0.05–0.4 | Share of non-catastrophe adult deaths due to predators. Sinclair et al. 2003: prey above ~150 kg have few predators and are mostly food-limited, so the share falls with body size; tyrannosaurids did take large ornithischians. ASSUMPTION within those bounds. |
| `predation.predator_equilibrium` | loguniform | 20–500 | ASSUMPTION: predator:prey counts ~1:10–1:1000, consistent with low large-theropod densities (Marshall et al. 2021). Calibrated model; mainly sets stochasticity. |
| `predation.predator_survival` | uniform | 0.6–0.95 | Tyrannosaurid survivorship (Erickson et al. 2006, Science 313:213) indicates low mortality in subadults and higher in adults; ASSUMPTION for a population average. |
| `predation.predator_specialization` | uniform | 0–1 | KEY ASSUMPTION - swept. 0 = generalist predators sustained by other prey. |
| `predation.detectability_beta` | uniform | 0–1.5 | Elk–wolf studies disagree: Hebblewhite & Pletscher 2002 (Banff): wolves encounter large elk groups more than their availability and kill more from them than encounters predict (detectability), yet individuals in large herds still gain from dilution; elk herd size also shifts with wolf presence (Creel & Winnie 2005). Range therefore allows groups to RAISE per-capita risk (beta > 1). v1 used 0–1. |
| `predation.vigilance_kappa` | uniform | 0–0.1 | Childress & Lung 2003: elk vigilance per individual declines with group size (dilution and/or detection). ASSUMPTION on magnitude. |
| `predation.p_multi_kill` | uniform | 0–0.1 | ASSUMPTION: multi-victim attacks are rare in large-predator systems. |
| `stressors.flood.rate` | loguniform | 0.05–1 | Subalusky et al. 2017: ~4.6 mass drownings/yr at Mara crossings, ~6,250 carcasses/yr (~0.5% of the migration). Groups caught at a crossing can die en masse (Hilda mega-bonebed: hundreds+ drowned). Small footprint, high in-footprint lethality. |
| `stressors.flood.footprint` | uniform | 0.005–0.1 |  |
| `stressors.flood.lethality` | uniform | 0.1–0.9 |  |
| `stressors.drought.rate` | loguniform | 0.03–0.3 | 2007–09 Amboseli drought: the 2010 Kenya–Tanzania census reports wildebeest down ~83% and wildebeest and zebra down >70% (secondary reports; see Okello et al. 2016). Severe droughts recur every few years to decades. |
| `stressors.drought.footprint` | uniform | 0.1–0.6 |  |
| `stressors.drought.lethality` | uniform | 0.05–0.7 |  |
| `stressors.ash.rate` | loguniform | 0.001–0.02 | ASSUMPTION: rare, highly lethal locally (cf. ashfall-buried assemblages, e.g. Jehol). |
| `stressors.ash.footprint` | uniform | 0.01–0.3 |  |
| `stressors.ash.lethality` | uniform | 0.5–0.95 |  |
| `stressors.disease.rate` | loguniform | 0.02–0.3 | Fey et al. 2015: disease is the most common cause of animal mass mortality events (~26% per press coverage of the paper), and mammal event magnitudes have not changed over time. ASSUMPTION on rates. |
| `stressors.disease.footprint` | uniform | 0.05–0.5 |  |
| `stressors.disease.lethality` | uniform | 0.02–0.3 |  |
| `taphonomy.habitat` | choice | floodplain, upland, coastal | Coarse categories |
| `taphonomy.base_burial_rate.floodplain` | loguniform | 0.1–2 | Overbank flooding buries surface remains within months to a few years (Gifford & Behrensmeyer 1977: a campsite buried by floods after 4 months). v1: 0.5–5. |
| `taphonomy.base_burial_rate.upland` | loguniform | 0.005–0.1 | ASSUMPTION: little sediment accumulation; Amboseli bones lie exposed until weathered (Behrensmeyer 1978). |
| `taphonomy.base_burial_rate.coastal` | loguniform | 0.05–1 | ASSUMPTION: deltaic and coastal-plain settings, intermediate. |
| `taphonomy.cause_burial_multiplier.background` | fixed | 1.0 |  |
| `taphonomy.cause_burial_multiplier.predation` | fixed | 1.0 |  |
| `taphonomy.cause_burial_multiplier.flood` | loguniform | 20–500 | Drowned carcasses are buried in the same flood or the next (Hilda: storm-related burial). Upper bound ~ burial within a day. |
| `taphonomy.cause_burial_multiplier.drought` | fixed | 1.0 |  |
| `taphonomy.cause_burial_multiplier.ash` | loguniform | 100–1000 | Ashfall burial in hours to days |
| `taphonomy.cause_burial_multiplier.disease` | fixed | 1.0 |  |
| `taphonomy.cause_scavenging_multiplier.predation` | uniform | 1–3 | Theropod tooth marks are rare in Mesozoic assemblages relative to Cenozoic ones and are mostly shallow scores (Hone & Rauhut 2010, Lethaia 43:232); Mygatt-Moore Quarry, ~29% of 2,368 elements bitten, is described as unusually high (Drumheller et al. 2020, PLOS ONE 15:e0233115): theropods consumed flesh but rarely processed bone, so a kill is only moderately closer to destruction than other carcasses. v1: 1–5. |
| `taphonomy.scavenging_rate` | loguniform | 0.2–10 | Rate at which an exposed carcass is destroyed beyond fossilizable (identifiable bone) state. Behrensmeyer 1978: bones become unrecognizable in ~10–15 yr; soft tissue is gone in days-weeks. Without bone-crushing scavengers (low theropod tooth-mark rates), destruction of a dinosaur skeleton plausibly takes ~1 month to ~5 yr. v1: 5–50 (1–10 weeks, mammal-like). |
| `taphonomy.satiation_sigma` | uniform | -0.3–0.6 | KEY ASSUMPTION - swept. Anchor: in Mara mass drownings terrestrial scavengers took only ~6–9% of soft tissue (Subalusky et al. 2017), implying strong satiation (sigma ~0.3–0.4 for clusters of ~10^3). Negative values: carcass concentrations attract more scavengers; kept as an adversarial possibility. EVIDENCE-BASED PRIMARY RANGE 0–0.4 (REPORT.md 5.1; scripts/sigma_constrained.py subsets this sweep): vertebrate scavengers per carcass ~100x lower at Mara mass drownings than at single carcasses (Handler et al. 2021, Ecosphere 12:e03326) gives sigma_scavenger ~0.3–0.8; diluted by non-satiable bone weathering, the effective sigma for bone destruction is ~0–0.4. Insect-driven soft-tissue decay speeds up with biomass (Mason et al. 2026, Ecology 107:e70560) but does not destroy bone. |
| `taphonomy.preservation_prob.floodplain` | loguniform | 0.002–0.05 | ASSUMPTION: probability a buried carcass yields at least one fossil element. Absolute level is very uncertain (Marshall et al. 2021: ~1 in 80 million T. rex individuals known as fossils overall); only relative values matter for R except through cluster effects. |
| `taphonomy.preservation_prob.upland` | loguniform | 0.0002–0.005 | ASSUMPTION: oxidizing, poorly preserving settings. |
| `taphonomy.preservation_prob.coastal` | loguniform | 0.002–0.05 | ASSUMPTION |
| `taphonomy.preservation_correlation` | fixed | 0.0 |  |
| `taphonomy.discovery_prob` | loguniform | 0.001–0.05 | ASSUMPTION: chance a site with one fossil is exposed and collected. Enters R linearly except through gamma. |
| `taphonomy.discovery_gamma` | uniform | 0–1 | KEY ASSUMPTION - swept 0-1. Evidence favours 0.5-1: sites are found from shed float, so richer beds are likelier found; Royle & Nichols 2003 detection model gives 1; outcrop cutting a spread-out bed exposes ~sqrt(n) bone, giving ~0.5 (own argument). REPORT.md section 5.4. |
| `simulation.years` | fixed | 200 |  |
| `simulation.burn_in_years` | fixed | 50 |  |

## Supplementary Table 2. Verdict under alternative ranges of scavenger satiation σ

Subsets of the full sweep (σ was sampled uniformly and independently, so each subset is an exact sample of the narrower range). The weakest ablation is the one that keeps the least of the median effect.

| σ range                               |   Points | Median R (95% CI)   | R > 1.1   | R < 1   | Weakest ablation   | Verdict              |
|:--------------------------------------|---------:|:--------------------|:----------|:--------|:-------------------|:---------------------|
| primary: sigma 0-0.4 (evidence-based) |    22222 | 1.159 (1.156–1.162) | 65%       | 8%      | S2a (35%)          | partially replicates |
| weathering-dominated: sigma 0-0.2     |    11111 | 1.123 (1.120–1.127) | 57%       | 10%     | S2d (32%)          | partially replicates |
| scavenger-dominated: sigma 0.2-0.6    |    22222 | 1.238 (1.233–1.242) | 76%       | 5%      | S2a (24%)          | partially replicates |
| v2 full sweep: sigma -0.3-0.6         |    50000 | 1.121 (1.119–1.123) | 55%       | 16%     | S2d (34%)          | partially replicates |

## Supplementary Table 3. Agent-based check of the shared-site-fate ablations (ρ = 1, 200 points, 10 replicates)

"Kept" is the ablated median log R over the full model's on the same points; pearson_r compares the two models point by point (log R).

| scenario                         |   ABM_median_R |   ABM_share_gt_1.1 |   ABM_kept |   cohort_median_R |   cohort_share_gt_1.1 |   cohort_kept |   pearson_r |
|:---------------------------------|---------------:|-------------------:|-----------:|------------------:|----------------------:|--------------:|------------:|
| P1_rho1                          |          2.068 |              0.905 |      1.000 |             1.933 |                 0.880 |         1.000 |       0.990 |
| P2_rho1_S0_null                  |          1.000 |              0.000 |    nan     |             1.000 |                 0.000 |       nan     |     nan     |
| P2_rho1_S2a_no_catastrophes      |          1.054 |              0.280 |      0.072 |             1.054 |                 0.250 |         0.080 |       0.862 |
| P2_rho1_S2b_no_satiation         |          1.850 |              0.930 |      0.846 |             1.698 |                 0.905 |         0.803 |       0.992 |
| P2_rho1_S2d_no_predation_effects |          1.821 |              0.875 |      0.824 |             1.805 |                 0.855 |         0.896 |       0.981 |
