# Pilot: can the Paleobiology Database test the counting-unit prediction?

*2026-12-07. Script: `scripts/pbdb_pilot.py`; tables: `results/tables/pbdb_pilot.md`. Data: PBDB occurrences (CC BY 4.0), downloaded 2026-12-07, stored in `data/raw/pbdb/` (not in git; query in the script header).*

## Verdict: no-go for PBDB as recorded; conditional go for a targeted MNI compilation

The model makes a sharp, testable prediction, but PBDB's abundance records can't test it, because bonebeds and skeletons are counted in different units. A test is feasible with minimum numbers of individuals (MNI) compiled from the literature for one well-documented formation, most promisingly the Dinosaur Park Formation. That's a few days of careful work, not hours.

## 1. The prediction is sharper than expected

Specimens per *discovered site*, gregarious ÷ solitary, equals R ÷ R_occ, so deaths cancel. That makes it comparable with field data, which have no death counts. And it diagnoses shared site fate directly:

| ρ | All ranges: median (IQR) | Evidence-based ranges: median (IQR) |
|---|---|---|
| 0 (independent) | 1.02 (1.00–1.07) | 1.02 (1.01–1.09) |
| 0.5 | 1.83 (1.29–3.55) | 2.70 (1.59–5.98) |
| 1 (all or nothing) | 2.40 (1.47–5.48) | 3.95 (2.04–10.4) |

If herding taxa show about the same number of *individuals* per locality as solitary taxa, preservation is close to independent, and the large specimen bias of §5.3–5.5 doesn't apply. If they show 2–4× as many, shared site fate is supported. This is worth adding to the paper's Discussion as a quantitative prediction, whatever happens with the data.

## 2. What the download contains

The download has 1,903 occurrences in 860 collections from five formations:

| Formation | Occurrences | Collections |
|---|---|---|
| Hell Creek | 741 | 284 |
| Dinosaur Park | 711 | 355 |
| Two Medicine | 204 | 85 |
| Horseshoe Canyon | 194 | 99 |
| Kaiparowits | 53 | 37 |

- **Abundance coverage:** 85% of occurrences carry a count.
- **Units:** 1,207 records are in "specimens", 393 in "individuals", 15 in elements or %-specimens, and 288 have none.
- **Identification level:** only 55% of occurrences are identified to genus, so clades (families) are the practical unit.

## 3. The blocker: bonebeds and skeletons are counted in different units

- **Bonebeds are mostly counted as bones.** Of 275 collections named as bonebeds or quarries, most record element or tooth counts: the Ruth Mason Quarry has 10,000 *Edmontosaurus* "specimens", Standing Rock 5,500, and the Drumheller bonebed 2,000. Only a handful give MNI. Examples: Centrosaurus BB 43 (57 individuals), the Albertosaurus bonebed (26), and the Styracosaurus bonebed BB 42 (10).
- **Skeletons are counted as individuals.**
- **Small taxa are mostly teeth from microsites.** Their counts measure screen-washing effort, not individuals.

So per-locality ratios swing by two orders of magnitude depending on the unit, and neither unit is the one the model counts (individuals per site):

| Mean per locality, bonebed clades ÷ no-bonebed clades | Ratio |
|---|---|
| "Specimens" (mostly bones and teeth), all five formations | 21 |
| "Individuals", all five formations | 1.23 |
| "Individuals", Dinosaur Park only | 1.74 |
| "Individuals", Hell Creek / Two Medicine / Kaiparowits | 0.90 / 0.97 / 1.00 |

The "individuals" ratios fall between the model's ρ = 0 and ρ = 0.5 predictions, but they're **not interpretable**. The largest bonebeds are mostly recorded as element counts, so they drop out of the "individuals" comparison, and that biases the ratio toward 1. The element counts inflate it by a factor that depends on disarticulation and collecting effort.

Clade classes here are provisional:
- **Bonebed clades:** Hadrosauridae and centrosaurines.
- **No-bonebed clades:** ankylosaurs, nodosaurs, pachycephalosaurs, thescelosaurids and leptoceratopsids.
- **Excluded:** theropods and chasmosaurines.

A real test would need each class justified with citations.

## 4. What a real test would need

1. **One formation, MNI throughout.** The Dinosaur Park Formation is best documented. It has about 20 ceratopsian bonebeds with published context (Eberth & Getty 2005), a long quarry record of articulated skeletons, and Royal Tyrrell Museum bonebed numbers that PBDB already links.
2. **MNI per locality from the primary literature** for every bonebed of the classified clades, and one individual per skeleton locality. Exclude microsites.
3. **Gregariousness assigned independently of the counts being tested.** For example, classify by clade, and run a sensitivity check that drops the taxa whose gregariousness rests mainly on these same bonebeds.
4. **The comparison:** mean MNI per locality, bonebed clades ÷ no-bonebed clades, set against the model's 1.0 vs 2–4 prediction, with a bootstrap over localities.

**Main risk.** Even with clean MNI data, the "bonebed clade" label partly reflects having bonebeds. That inflates the ratio, so the test can reject ρ ≈ 0 more convincingly than it can confirm high ρ.

## Recommendation

- Add the death-free prediction (§1) to the manuscript's Discussion now. It's cheap, and it makes the paper's main result testable.
- Decide separately whether the Dinosaur Park Formation MNI compilation is worth a few days. It would turn the prediction into an estimate of ρ, which is the paper's most uncertain parameter.
