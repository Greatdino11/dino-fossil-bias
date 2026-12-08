# Supplementary Text 1. ODD protocol for the agent-based model

This description follows the ODD protocol (Overview, Design concepts, Details; Grimm et al. 2020). The model is implemented in `src/dinosim/abm.py`, and its tests are in `tests/test_abm.py`.

## 1. Purpose and patterns

**Purpose.** The model asks whether a gregarious species leaves more fossils per death than an otherwise identical solitary species. It is an independent implementation of the question answered by the cohort model in the main text. Its job is to test whether that model's results depend on its structural shortcuts: an annual time step, groups re-formed each year at exactly size *g*, independent event hits, per-group predation hazards, and a carcass-pile fate solved once at the pile's initial size.

**Patterns used to evaluate the model.**
- *R* = 1 when both species are solitary (null), and when all clustering mechanisms are switched off.
- The solitary species' realized predation share matches the calibrated target.
- Populations stay near the equilibrium population size.
- The share of the landscape hit by an event matches the event's footprint.
- Carcass destruction without burial follows the specified rate.

Each is a unit test.

## 2. Entities, state variables and scales

| Entity | State variables |
|---|---|
| **Landscape** | 20 × 20 torus of patches. A patch has no state except whether a flood or ashfall hit it this month. |
| **Herd** (one per group; solitary animals are herds of size 1) | Size; current patch. |
| **Species** (two per run: gregarious with target group size *g*, solitary with *g* = 1) | Its herds; predator number *P*; kills this year; deaths by cause. |
| **Carcass spot** (carcasses that died together at one place and time) | Number of exposed carcasses remaining; cause of death; patch. |
| **Buried site** | Number of carcasses buried together. |

**Scales.** The time step is one month. A run lasts the parameter row's simulation years (200), of which the first 50 are burn-in and are not recorded. A 40-year tail follows with no new deaths, so every recorded carcass is either buried or destroyed.

## 3. Process overview and scheduling

Each year:
1. **Draw the year's catastrophes.** For each stressor (flood, drought, ash, disease), the number of events is Poisson(rate). Each event covers a contiguous square block of patches. The block is the smallest that covers at least the event's footprint, and the event is thinned so that the expected fraction of the landscape hit equals the footprint exactly. Lethality is drawn from a beta distribution with the stressor's mean, and each event is assigned a random month.

Then, each month, for each species in turn:

2. **Movement.** Every herd is placed in a random patch.
3. **Catastrophes.** Each herd in an event's block loses Binomial(size, lethality). Its dead form one carcass spot.
4. **Predation.** The number of attacks on each herd is Poisson($a\,P\,g^{\beta}\,v(g)\,\Delta t$) for a herd of size *g*, with $v(g) = 1/(1+\kappa(g-1))$. That gives a per-capita hazard of $a\,P\,g^{\beta-1}\,v(g)$. Each attack kills one animal. With probability $p_\mathrm{multi}$ it is instead an ambush that kills 1 + Poisson(1) animals, capped at herd size, at one spot. Kills are counted toward predator recruitment.
5. **Background deaths.** Each animal dies with probability $1-\exp(-m/12)$, where *m* is the annual background mortality hazard. Each such death is a lone carcass spot.
6. **Births.** Births are Poisson($N\,b_0\,\Delta t/(1+N/N^*)$), a Beverton–Holt form. Gregarious calves join their mothers' herds, allocated in proportion to herd size; solitary offspring each form a new herd of 1.
7. **Taphonomy.** See 7.3.

At the end of each year:

8. **Fission–fusion** (gregarious species only). Herds larger than 2*g* split into herds of *g*. Herds smaller than *g*/2 are merged at random until each reaches *g*/2.
9. **Predator update.** $P \leftarrow \mathrm{Binomial}(P,\ \text{survival}) + \mathrm{Poisson}(\text{conversion} \times \text{kills}) + \mathrm{Poisson}(\text{external recruitment})$.

The two species share the catastrophe draws, the landscape and the burial footprints, but each has its own predators and carcasses.

## 4. Design concepts

- **Basic principles.** Mass deaths cluster carcasses; predation is a per-herd process; carcass fate is a race between burial and destruction, in which destruction per carcass depends on pile size.
- **Emergence.** Herd-size distributions, predator dynamics, predation and catastrophe shares, the distribution of pile sizes at burial, and *R*.
- **Adaptation, objectives, learning and prediction.** None. Agents follow fixed rules.
- **Sensing.** None.
- **Interaction.** Indirect. Predators respond to kills, so prey and predator numbers are coupled. Carcasses interact through pile size (satiation) and through shared burial in an event footprint.
- **Stochasticity.** Event numbers, footprints, lethalities, attacks, deaths, births, movement, fission–fusion merges, burial times and carcass destruction are all random. Preservation and discovery are handled as exact expectations given the burial history.
- **Collectives.** Herds.
- **Observation.** Over the recorded years: deaths by cause; the sizes of all buried sites; expected specimens and expected discovered sites per species. *R* = (expected specimens per death, gregarious) ÷ (expected specimens per death, solitary).

## 5. Initialization

Each species starts at the equilibrium population $N^*$, split into herds of *g* (with a remainder herd). Predators start at their calibrated equilibrium. Exposed carcass spots and buried sites start empty. The 50-year burn-in removes the effect of these starting conditions.

## 6. Input data

None. Each run reads one parameter row from the shared Latin hypercube sample (`config/params.yaml`, `config/scenarios.yaml`) and one random seed.

## 7. Submodels

### 7.1 Predation calibration

The attack rate *a*, predator conversion and external recruitment are set by `predation.calibrate` so that, at $N^*$ and the predator equilibrium, predation causes the target share of the *solitary* species' deaths. That share is defined as $h^*/(h^*+m)$, with $h^*$ the equilibrium predation hazard. This calibration is shared with the cohort model by design. It is a definition of the parameters, not model structure.

### 7.2 Births

The per-capita birth rate at $N^*$ must balance the total death hazard of a solitary animal. So

$$b_0 = 2\left(m + h^* - \ln(1-s)\right),$$

where *s* is the expected annual catastrophe mortality.

### 7.3 Taphonomy (each month)

For each exposed spot with *n* carcasses:
- **Burial rate.** The base burial rate times the cause's burial multiplier. If a flood or ashfall hit the spot's patch this month, the rate is raised to the fast flood/ash burial rate (bystander burial).
- **Destruction rate per carcass.** The scavenging rate × the cause's destruction multiplier × $n^{-\sigma}$, using the spot's *current* size *n*.
- **Update.** A burial time is drawn from an exponential distribution with the burial rate. Each carcass survives destruction until min(burial time, one month) with probability $\exp(-\text{rate} \times \text{time})$. If the burial time falls within the month, the surviving carcasses become a buried site.

### 7.4 Preservation and discovery (after the run)

For each buried site of *b* carcasses, the model computes the expected number of specimens and the probability that the site is discovered:
- The number preserved is beta-binomial with mean *bp* and intra-site correlation ρ (binomial when ρ = 0; all or nothing when ρ = 1).
- A site with *n* preserved carcasses is discovered with probability $1-(1-d)^{n^{\gamma}}$.

Both expectations are exact sums over the preserved-number distribution (`taphonomy.expected_given_buried`), shared with the cohort model.

## Reference

Grimm, V. et al. 2020. The ODD protocol for describing agent-based and other simulation models: a second update to improve clarity, replication, and structural realism. *Journal of Artificial Societies and Social Simulation* 23(2):7. doi:10.18564/jasss.4259.
