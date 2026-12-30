# KRONOS — Research Findings

The full write-ups behind every experiment. Each was pre-registered in
[`docs/design/`](design/) and validated on synthetic ground truth (a numbered
`GATE X*`) before touching real data. For the map of which module and gate
backs each study, see [the research index](README.md). The core results are on
~48 liquid US equities/ETFs, 2010–2026, Yahoo adjusted OHLC; the transfer
studies extend the battery to Japan, Europe, Asia-EM, crypto (2017–2026), and
13 FX crosses.

- [KRONOS-X — the six pre-registered questions](#kronos-x--the-six-pre-registered-questions)
- [KRONOS-X² — regimes or fat tails?](#regimes-or-fat-tails)
- [KRONOS-LAWS — invariance hunting](#kronos-laws--invariance-hunting)
- [KRONOS-CLOCK — is systemic risk just correlated clocks?](#kronos-clock--is-systemic-risk-just-correlated-clocks)
- [KRONOS-SURGE — the structure of the surges](#kronos-surge--the-structure-of-the-surges)
- [KRONOS-BITS — the information budget of the market](#kronos-bits--the-information-budget-of-the-market)
- [KRONOS-ARROW — entropy production](#kronos-arrow--entropy-production)
- [KRONOS-CRITICAL — are crashes critical transitions or shocks?](#kronos-critical--are-crashes-critical-transitions-or-shocks)
- [KRONOS-REFLEX — how endogenous is the market?](#kronos-reflex--how-endogenous-is-the-market)
- [KRONOS-CONSTANTS — which market laws are actually constant?](#kronos-constants--which-market-laws-are-actually-constant)
- [KRONOS-DECATHLON — the minimal market](#kronos-decathlon--the-minimal-market)
- [KRONOS-DECATHLON-2 — is expectation the missing organ?](#kronos-decathlon-2--is-expectation-the-missing-organ)
- [KRONOS-DECATHLON-3 — the fixed point of mutual anticipation](#kronos-decathlon-3--the-fixed-point-of-mutual-anticipation)
- [KRONOS-DECATHLON-4 — the ceiling is structural; the line closes](#kronos-decathlon-4--the-ceiling-is-structural-the-line-closes)
- [KRONOS-DECATHLON-R — referee-driven robustness and attribution](#kronos-decathlon-r--referee-driven-robustness-and-attribution)
- [KRONOS-DECATHLON-R2 — the follow-up program](#kronos-decathlon-r2--the-follow-up-program-whitening-order-power-real-benchmarks-orientation)
- [KRONOS-TRADE — the deployable system](#kronos-trade--the-deployable-system)
- [KRONOS-TRANSFER — does market structure cross borders?](#kronos-transfer--does-market-structure-cross-borders)
- [KRONOS-CRYPTO — do the laws survive outside equities?](#kronos-crypto--do-the-laws-survive-outside-equities)
- [KRONOS-EDGE — fixing the engine's structural drag](#kronos-edge--fixing-the-engines-structural-drag)
- [KRONOS-FX — the third vertex of the microstructure triangle](#kronos-fx--the-third-vertex-of-the-microstructure-triangle)
- [KRONOS-EDGE2 — the research-licensed performance program](#kronos-edge2--the-research-licensed-performance-program)
- [KRONOS-HARVEST — is the monthly direction channel fully harvested?](#kronos-harvest--is-the-monthly-direction-channel-fully-harvested)
- [KRONOS-MOMTILT — harvesting the monthly direction bits](#kronos-momtilt--harvesting-the-monthly-direction-bits)

---

## KRONOS-X — the six pre-registered questions

| Q | Question | Answer |
|---|----------|--------|
| Q1 | Does the market have more than 3 regimes? | **Mixed.** HMM predictive log-score rises through K=5, but the jump model peaks at K=3 — extra HMM states buy distributional flexibility (fat tails), not new economic regimes. |
| Q2 | Do explicit (semi-Markov) durations beat the HMM? | **No.** Duration-HMM ties plain HMM out of sample (3.1669 vs 3.1689 nats/day) — an honest negative; the test provably had power on synthetic semi-Markov worlds. |
| Q3a | Can we beat EWMA vol forecasts? | **Yes — HAR-RV**, decisively: QLIKE 0.417 vs 0.511, Diebold-Mariano −7.1 (p<0.001). GJR-GARCH ties HAR. |
| Q3b | Is volatility rough? | **Yes: H ≈ 0.10** (CI [0.08, 0.13]) on SPY Garman-Klass log-vol — replicating Gatheral-Jaisson-Rosenbaum on our own 16 years; stable across subwindows; cross-sectional median 0.07. |
| Q4 | Does online learning beat hand-made regime gates? | **All tie (Sharpe ≈ 0.99).** The sleeves are too correlated through the shared HRP backbone for blend weights to matter — the backbone does the work. |
| Q5a | Does RMT denoising beat Ledoit-Wolf? | **No** on this universe (LW 5.84% vs RMT 6.04% realized min-var vol): with N=48, T=252 the noise is mild; RMT is built for far wider universes. |
| Q5b | Does a min-CVaR LP beat HRP? | **Marginally yes**: it delivers what it optimizes (realized CVaR 1.24% vs 1.34%) at comparable Sharpe (1.07 vs 1.03). |
| Q6 | Is the strategy statistically real? | **Returns yes, selection no.** Bootstrap Sharpe CI [0.47, 1.45] excludes zero, but DSR = 0.60 after N=179 trials and PBO = 0.45: the edge over sibling configurations is not certifiable — the test most backtests never run, run on ourselves. *(Recomputed after [EDGE](#kronos-edge--fixing-the-engines-structural-drag): DSR 0.64, N=181, PBO unchanged.)* |
| — | Does classic stat-arb still work? | **No — alpha decayed.** Avellaneda-Lee eigenportfolio stat-arb: −1.3%/yr (SR −0.24) despite the implementation extracting planted OU residuals at Sharpe 2.4 in its gate. Replicates the documented post-2008 decay. |

**Synthesis:** the regime-gated HRP core (Sharpe 0.95, maxDD −14% at the time
of this study — pre-[EDGE](#kronos-edge--fixing-the-engines-structural-drag))
beats both stat-arb overlays; vs SPY it matches Sharpe at half the drawdown.
The science's biggest wins: HAR-RV for vol, the rough-vol replication, and the
forensic honesty about what is and isn't certifiable.

<a id="regimes-or-fat-tails"></a>

## KRONOS-X² — regimes or fat tails?

The headline result of the project. Q1's "mixed" answer is resolved by a
control experiment: a **Student-t HMM** (own ECM: latent gamma scale weights
inside forward-backward, per-state ν via the digamma equation) that models fat
tails *within* states.

| Study | Result |
|---|---|
| **K-hallucination Monte Carlo** (true K=3 worlds) | On the fat-tailed world, Gaussian-HMM model selection chooses K>3 in **88%** of seeds (6/8 pick K=5); the t-HMM overfits only 38% (vs a 50% base rate on Gaussian worlds for both). **Gaussian HMMs hallucinate regimes from fat tails.** |
| **Real data (walk-forward, eval 2019+)** | The Gaussian K-curve rises (3.169→3.189, K=3→5) exactly like the fat-world MC; the **t-HMM curve is flat at K=3** (T5 vs T3: AG +0.04, p=0.97). A two-state t-HMM (3.1895) matches the five-state Gaussian (3.1888). **Verdict: ~3 regimes + fat tails, not 5 regimes.** |
| **Market tail structure** (t-HMM K=3, per-state ν) | Bull ν≈17 (mildly fat), **Volatile ν≈3.7 (extremely heavy)**, Bear ν≈300 (≈Gaussian). The volatile regime carries the tail surprises; crash regimes are "predictably bad". |
| **Formal inference** | Amisano-Giacomini: t-HMM-3 beats SJM-3 (p=0.011), beats Gaussian-3 and DurHMM marginally (p≈0.06); Hansen-Lunde-Nason **Model Confidence Set** (α=10%) eliminates SJM-3, best member T5 (statistically tied with T3). |
| **Does roughness forecast?** (RFSV kernel forecaster) | RFSV crushes EWMA (AG +5.5), ties GARCH, **survives the vol-model MCS** — but HAR wins the pairwise test (AG −2.3, p=0.022). Roughness forecasts competitively at daily horizons; it doesn't dethrone HAR. |

New machinery, all gated on synthetic ground truth first: Student-t HMM ECM
(Gate X11: ν recovery ±0.6), Amisano-Giacomini tests (Gate X12: 4.5% empirical
size), Model Confidence Set (88% coverage / 88% power), RFSV fractional-kernel
forecaster (Gate X13).

## KRONOS-LAWS — invariance hunting

Strategy shift: hunt laws, not alphas. Three killable screens, two survived:

| Screen | Verdict |
|---|---|
| **L1 — One-Clock Hypothesis** (returns are conditionally Gaussian given the realized-vol path) | **Survived spectacularly.** Median kurtosis across 48 assets: 12.6 → **2.60**; fitted ν: 3.3 → ~200; cross-asset KS distance only **1.10× the sampling floor** — after deformation, equities, bonds, gold, and credit share one distribution. |
| **P1b — the causal closure of the X² paper** | On deformed returns the Gaussian K-rise(3→5) goes **+0.0199 → −0.0042** and all t-HMM ν → Gaussian. The hallucinated regimes die with the tails: mechanism → cause → cure, one arc. |
| **L2 — parameter-free kurtosis law** (kurt = 3e^{4·Var(log σ)}) | **Killed, informatively**: log-corr 0.27, median excess +7.1 — most unconditional kurtosis is day-specific (jumps/gaps), not slow SV. |
| **L3 — multifractal universality** | **Survived the pre-registered bar**: intermittency λ² median 0.079, IQR [0.063, 0.091] across all assets — with the known tail-confound caveat (see CLOCK). |

Gate X14 first proved the machinery on simulated SV worlds and identified the
noise-injection trap (standardizing by an unsmoothed proxy *adds* tails) before
real data.

## KRONOS-CLOCK — is systemic risk just correlated clocks?

Raw returns crash *together* far more than any Gaussian copula allows.
Contagion — or just correlated volatility clocks? All 1,128 pairs tested
against finite-sample Gaussian-copula nulls (rank-calibrated), under two
deformations. Gate X15 proved the test can both exonerate (correlated clocks,
no jumps → 0% false convictions) and convict (joint-jump world → 87%
detection).

| Version | pairs above null 95% (q=5%) | median excess λ |
|---|---|---|
| raw returns | **93%** (equities 97%) | +0.109 |
| ÷ same-day clock | **15%** | +0.012 |
| ÷ lagged clock | **71%** | +0.058 |

**Verdict: systemic tail risk IS correlated clocks — but the clocks themselves
crash together unpredictably.** Conditional on the realized vol paths,
cross-asset dependence is ~Gaussian copula (clocks explain ~89% of the
joint-tail excess). Relative to yesterday's information, 71% of pairs still
exceed the null: joint crashes are common *volatility surges* no single-asset
model can forecast. Along the way: the "universal multifractality" (L3) was
**entirely the clock** — λ² goes 0.079 → −0.006 after deformation.

## KRONOS-SURGE — the structure of the surges

CLOCK's irreducible object — the common, unpredictable clock surge —
interrogated directly (gate X16 caught en route that *trailing* smoothing
mechanically manufactures a false arrow of time):

| Screen | Verdict |
|---|---|
| **S1 — does the clock have a clock?** | Yes, it clusters (AC₁\|u\| = +0.15, kurt 3.9) — **but the one-clock law does NOT recurse**: meta-deformation fails to gaussianize clock innovations (kurt 4.25 after). Returns are conditionally Gaussian given vol; vol is *not* conditionally Gaussian given vol-of-vol. The cascade terminates after one level — volatility has irreducible jumps. |
| **S2 — the arrow of time (Zumbach)** | **Faint in daily bars**: median Z +0.11, 4% of assets individually significant. The leverage class structure is textbook: SPY L(1–10) = −0.121, GLD ≈ 0, TLT = +0.030 — equities leverage, safe havens inverse. |
| **S3 — surge intensity forecastable?** | Joint-tail days are **2.1× more frequent** after high meta-clock terciles (3.2% → 6.8%) — but the block-bootstrap CI [0.97, 6.74] *narrowly includes 1*. Reported as suggestive, not significant. |

## KRONOS-BITS — the information budget of the market

How many bits/day does the past leak about the future, and what Sharpe could
ANY strategy achieve? (Kelly: the maximum log-growth edge equals the mutual
information.) Estimators gated against closed-form Gaussian/AR truth (X17).

| Channel | bits/day | meaning |
|---|---|---|
| direction, h=1 (SPY) | **0.0007** (not significant; 6/48 assets pass) | the daily sign channel is **closed** |
| direction, h=21 | 0.016 (significant) | slow trend/regime information exists at monthly horizon |
| **magnitude (vol), SPY** | **0.397** (era-stable) | the market broadcasts how big tomorrow will be, ~600× louder than which way |
| total next-day return | 0.199 | almost entirely magnitude information |

The **direction-only Sharpe ceiling is 0.48** — below buy-and-hold beta; even a
perfect daily sign-reader of our feature set loses to the index. KRONOS's edge
is slow tilts plus vol-targeting (the magnitude channel), not timing. Direction
bits that existed pre-2018 (0.009) are **zero post-2018** — the sign channel
closed within our own sample.

## KRONOS-ARROW — entropy production

The general irreversibility measure EP = KL(forward paths ‖ reversed paths), of
which SURGE's Zumbach statistic was a weak projection. Estimator calibrated on a
cyclic Markov chain with closed-form EP (2.04 measured vs 2.10 true bits); gate
X18.

| Series | assets with an arrow | median net EP |
|---|---|---|
| raw returns | **14/48** (SPY: 0.019 bits) | 0.0005 |
| vol clock (weekly innovations) | **11/48** | 0.0030 |
| deformed returns | 6/48 (≈ false-positive rate) | **0.0000** |

**Verdict: the arrow of time lives in the return↔clock coupling and the clock's
own fast-up/slow-down asymmetry — vol-deformation erases it.**

## KRONOS-CRITICAL — are crashes critical transitions or shocks?

The project's most paper-shaped result, on the contested Sornette/Scheffer
question. Naive financial early-warning studies are circular ("variance rises
before a vol spike" is trivially true). The non-circular question: does the
**critical-slowing-down signature** (restoring force φ→1) predict crashes
*beyond the contemporaneous volatility level*?

**Method (the contribution as much as the result):** crash onset = forward
20-day return below a causal 5% quantile (price-based, not vol-defined);
**incremental walk-forward AUC** of {vol + CSD} over {vol}, embargoed with
purged CV; stationary- and cluster-bootstrap CIs; and a **synthetic fold/shock
gate (X20)** proving the pipeline both convicts (fold bifurcation: +0.63) and
exonerates (shock process: +0.03, CI includes 0).

**Result — shock-dominated, with a vestigial tipping signature:** median
incremental AUC across 48 assets ≈ **0** (−0.0018); only 48% of assets positive
(sign-test p = 0.67). **True null, not low power**, proven two ways: the
benchmark itself predicts crashes, and the measured pre-crash φ precursor is
**+0.10 std — ~8× weaker than the fold bifurcation's +0.84 std**.

**Conclusion: market crashes are statistically closer to shocks than to
critical transitions** — a rigorous debunking of EWS-in-markets, with a
confound-killing methodology the contested literature lacks.

## KRONOS-REFLEX — how endogenous is the market?

The **Hawkes branching ratio** n — the fraction of extreme events that are
aftershocks of other events — decomposed by **volatility deformation**.

- **Raw** extreme-return events give median **n = 0.68** [0.61, 0.73] across 48
  assets — near-critical, **replicating Filimonov–Sornette**.
- **Vol-clock-deformed** events collapse to **n = 0.25** [0.20, 0.30] — sitting
  *at* a no-self-excitation null. **64% of the market's famous near-criticality
  is volatility clustering, not reflexivity.**
- Genuine day-scale jump-cascade reflexivity is statistically **absent**, did
  **not** rise post-2018 (opposite to the "vol-targeting-grew-reflexivity"
  hypothesis), and is **no higher for systemic than idiosyncratic** events.

Gate X21 anchors it: a pure stochastic-vol world with *zero* self-excitation
registers raw n = 0.74 that deformation reveals as 0.15. **At the daily horizon,
the market's apparent self-organized criticality is a volatility-clustering
illusion.**

## KRONOS-CONSTANTS — which market laws are actually constant?

The *Adaptive Markets* question. Each law is estimated across 5 era-windows and
classified by a variance-ratio + bootstrapped-trend test (gate X22: 8%
false-drift rate, 100% real-drift detection).

| Law | Verdict | Across eras |
|---|---|---|
| Leverage effect | **CONSTANT** | ~−0.05 every era |
| Branching ratio (raw) | **CONSTANT** | ~0.65 every era |
| Branching ratio (deformed) | **CONSTANT** | noisy but no trend |
| Roughness H | regime-varying | ~0.06, spikes to 0.12 in 2020 |
| One-clock kurtosis | regime-varying | always in [3.2, 3.7] — the law *always* holds |
| Clock commonality | regime-varying | peaks 0.81 in 2020, falls to 0.53 — crisis-driven |
| Fat-tail kurtosis | drifting | 5.6→12.2 (COVID-step), the only secular mover |

**Verdict: the market's *mechanism* constants are constant** — the leverage
effect, self-excitation ratio, and one-clock collapse hold in every era. What
varies is crisis *intensity*, peaking in 2020 and reverting. Clock commonality
even *fell* after 2020, refuting the ETF-ization hypothesis. **No support for
the Adaptive-Markets view of secularly-evolving structure.**

## KRONOS-DECATHLON — the minimal market

What is the smallest mechanism that scores like a real market? Ten events
distilled from our findings — calibrated so **real SPY scores 10/10 and GBM
exactly 3/10** (gate X19). A minimal flow-based agent market (fundamentalists,
chartists, vol-targeters, market makers, multi-horizon cohorts) ablated
ingredient by ingredient:

| Config | Score | What it buys |
|---|---|---|
| G / F (noise, fundamentals) | 3/10 | the Gaussian events come free |
| FC (+ chartists) | **1/10** | chartists alone are toxic — momentum leak destroys even efficiency |
| FV (+ **vol-targeters**) | 5/10 | **the star hypothesis**: the de-leveraging spiral buys the wild one-sided facts — fat tails, leverage, clock up-jumps, crash asymmetry |
| FCVM (+ market makers) | 5/10 | efficiency and wildness come from *different agents* |
| FCVMH (+ multi-horizon) | 4/10 | heterogeneity fails both ways — **D4 refuted** |

**The ceiling is 5/10, and the five missing events are diagnostic:** no flow
configuration buys long memory, the arrow-in-the-coupling, or information-free
signs. **The minimal market's missing organ is expectation** — anticipatory
agents who trade against predictable flows. The sharpest mechanism statement
the project produced about what makes real markets real.

## KRONOS-DECATHLON-2 — is expectation the missing organ?

DECATHLON's conclusion was a testable hypothesis, so we tested it
([DESIGN18](design/DESIGN18.md), pre-registered with a one-pass tuning budget
and a kill criterion before any battery run). One new agent type: an
**anticipator** who front-runs the vol-targeters' mechanical flow using only
public information — it reconstructs their EWMA vol estimate from the tape,
forecasts the integrated future de/re-leveraging under vol reversion to the
targeters' own target, and holds capped inventory against it
(`I* = clip(kA·kV·(L_eq − L̄), ±capA)`, three parameters). Gate **X30**
licenses the mechanism before any score is read: the flag off is
byte-identical to the old simulator (pinned hashes — X19's SPY-10/GBM-3
calibration untouched), the forecast is causal (tampering with future returns
leaves the trade prefix unchanged), and on a deterministic toy flow the
anticipator profits and damps the flow's price impact (impact per unit of
arriving mechanical flow 1.00 → 0.75). The agent *works*.
The hypothesis doesn't:

| Config | Score | Event pattern |
|---|---|---|
| FCVM (best-old, control) | 5/10 | fails E3 E4 E7 E8 E9 |
| **FCVM+A** (the hypothesis) | **5/10** | fails E3 E4 E7 E8 E9 — **identical** |
| FV+A | 5/10 | fails E1 E3 E4 E8 E9 — identical to FV |
| F+A (no vol-targeters) | 3/10 | = F exactly |

**D2-1 REFUTED.** The pre-registered kill criterion fires: after the single
tuning pass (first shot 4/10; 18-point grid, best 5/10) the score never
exceeds the flow-only ceiling. **D2-2 REFUTED** — the events anticipation was
supposed to buy did not move: direction bits went *up*, not away (0.018 →
0.020 at the frozen setting, 0.039 at full strength kA=1), and the long-memory
events stayed flat (8-week clock AC ~0.02 vs the 0.12 bar). **D2-3 HELD**:
without vol-targeters the anticipator buys nothing (F+A = F = 3/10) —
expectation indeed needs a predictable flow to trade against; it just doesn't
fix anything when it has one.

**Why it fails is the finding.** The tuning grid is monotone: the harder the
anticipator trades, the *worse* the market scores — E1 breaks (its unwind adds
reversal, ac1 −0.09 → −0.35 as kA rises), E2 erodes (it damps the very spiral
that generates the tails, kurt 8.8 → 4.6), and the sign leak *grows* (bits up
to 0.039), because the anticipator's inventory is driven by the same slow
public vol state as the flow it front-runs — its own trades are exactly as
forecastable as what it absorbs. One layer of expectation doesn't remove the
predictable flow; **it reproduces the leak one derivative earlier**, while
eating the wildness. The battery's preferred anticipator is the weakest one on
the grid — the market scores best when the anticipator barely trades. So the
missing organ is not *an* anticipator: information-free prices are a **fixed
point of mutual anticipation** (anticipators of anticipators, all the way to
rational expectations), not a fifth flow you can bolt on. A refutation with a
working gate — DECATHLON's ceiling stands, and it now says something sharper:
the five missing events cannot be bought by any single boundedly-capitalized
agent trading against public state.

## KRONOS-DECATHLON-3 — the fixed point of mutual anticipation

DECATHLON-2's refutation named its own successor: if one anticipator merely
re-leaks the sign one derivative earlier — its inventory rides the same
public vol state as the flow it front-runs — then maybe information-free
prices require the **fixed point of mutual anticipation**: anticipators who
also anticipate *each other's* flows, the anticipation operator iterated
until the forecastable component of TOTAL flow goes to zero. We built it
([DESIGN20](design/DESIGN20.md), budgets fixed before any run: K=5
iterations exactly, DECA2's frozen parameters per layer, the same eval seeds
so the ablation is comparable). Layer k front-runs the residual forecastable
flow left by the k−1 layers beneath it, so the stack's model-implied
residual contracts geometrically, `(1−kA)^K → 0`. Gate **X32** licenses the
mechanism first: flag-off and K∈{0,1} are byte-identical to the DECA2
simulator (pinned hashes — X19 and DECA2's published rows both protected),
the iterated path is causal under future-tampering, and on the deterministic
toy world the operator *provably contracts* — the forecastable-flow fraction
falls **1.000 → 0.750 → 0.237** at K = 0 → 1 → 5, exactly the `(1−kA)^K`
theory. The operator works. The hypothesis dies on its own terms:

| Config | Score | Event pattern | E9 bits (median) |
|---|---|---|---|
| K=0 (FCVM, control) | 5/10 | fails E3 E4 E7 E8 E9 | 0.0184 |
| K=1 (DECA2's layer, byte-identical) | 5/10 | fails E3 E4 E7 E8 E9 | 0.0200 |
| **K=5 frozen carry-over** | **3/10** | fails E1 E3 E4 **E5** E7 E8 E9 | **0.0257** |
| K=5 tuned (contingent pass) | 5/10 | fails E3 E4 E7 E8 E9 | 0.0168 |

**D3-1 REFUTED — the kill criterion fires.** The sign leak does not close at
the fixed point; it *grows monotonically in K* (bits 0.0184 → 0.0200 →
0.0257) while the model-space forecastable flow shrinks toward zero. The
frozen stack is a two-event **regression**: it breaks E1 (its unwind adds
reversal, ac1 −0.075 → −0.247) and kills E5 (leverage −0.095 → −0.030 — it
absorbs the very spiral that generates the leverage effect), while tails
erode (kurt 6.8 → 5.3) and crash asymmetry collapses (tail ratio 45 → 4.3).
So **D3-2 is REFUTED too**: at carry-over strength, rational front-running
*does* kill the wild facts — E5 outright, E2/E10 by erosion. The regression
triggered the pre-registered contingent pass (6 candidates, tuning seeds
900–903): best 5/10, tied across the three weakest settings, and the
pre-declared tie-break again picked the weakest — kA=0.05, effective stack
strength 0.226, *weaker than DECA2's single layer*. Read once on the eval
seeds: 5/10, failing exactly FCVM's five events, E9 at 0/8. The DECA2
selection pattern repeats one level up: the battery pays for less
anticipation at every opportunity, never more. D3-3 (what flow-rationality
cannot buy) is thereby not evaluable as posed — but its answer is the whole
table: the residual failure set at the market-preferred stack is
**identical to FCVM's**; depth bought nothing.

**Why it fails is the finding, again — and it is sharper than DECA2's.**
Away from the caps, the K-layer stack is algebraically equivalent to ONE
anticipator of strength `1−(1−kA)^K`: mutual anticipation of *this* operator
class deepens into a stronger single anticipator, and DECA2 already measured
that stronger is worse. The contraction that defines the fixed point is an
**open-loop** property — licensed by X32c against an exogenous tape — and it
does not survive **closed-loop** equilibrium: every layer's inventory is a
function of the same slow public vol state, so the stack's own price impact
regenerates exactly the forecastable structure the model says it removes.
Model-space forecastable flow ↓ (1.00 → 0.24) while market-space sign
leakage ↑ (0.018 → 0.026) — the two curves move in opposite directions,
which is the cleanest statement the project has of why rational-expectations
arguments cannot be reached by stacking boundedly-capitalized flow traders.
The ceiling stands at 5/10 for the third time, now against the strongest
member of its own critique: the five missing events (E3 E4 E7 E8 E9) cannot
be bought by *any depth* of mutual anticipation over public state —
information-free prices are not the fixed point of this operator, because
the leak lives in the state-riding structure of the flows themselves, not in
any finite failure to anticipate them.

## KRONOS-DECATHLON-4 — the ceiling is structural; the line closes

DECA2 and DECA3 killed every agent that TRADES against the forecastable flow
— an anticipator's inventory rides the same slow public state, so its trades
re-leak what they absorb. One hypothesis survived that diagnosis:
**price-setting rationality**. A market maker who does not trade but QUOTES —
pre-adjusting the price by the expected impact of the forecastable flow so
the information is absorbed into the price *level* instead of the return
([DESIGN22](design/DESIGN22.md), pre-registered as the third and **final**
attempt on the expectation line, closure clause included). The maker reuses
DECA2's causal public-state forecast, holds no inventory, adds no flow, and
draws no noise: `q_t = λ·lam·F̂_t`, `r_t = lam·D_t + (q_t − q_{t−1})`.
Because its forecast state IS the targeters' public state, the quote
revision telescopes *exactly* against the mechanical flow — at full skew the
forecastable component's price impact vanishes from returns by algebraic
identity, not by tuning. Gate **X34** licenses all of it before any score is
read: flag-off is byte-identical (X30/X32 pins reproduced), the quote path
is causal under future-tampering, and on the deterministic toy world the
leak estimator corr(f_mech,t, r_{t+1}) collapses **+0.66 → −0.06** while
the flow series itself is untouched (max deviation 4.5% of peak, total
re-leveraging identical) — absorption into the level, not suppression of
the flow. The mechanism is perfect. The market still refuses it:

| Config | Score | Event pattern | E9 bits (median) |
|---|---|---|---|
| FCVM (control) | 5/10 | fails E3 E4 E7 E8 E9 | 0.0184 |
| **FCVM+Q(1.0)** (the theory case) | **1/10** | fails **everything but E6** | **0.0237** |
| FCVM+Q(0.5) | 3/10 | fails E1 E2 E3 E4 E7 E8 E9 | 0.0180 |
| Q(0.05) tuned (contingent pass) | 5/10 | fails E3 E4 E7 E8 E9 | 0.0176 |

**D4-1 REFUTED — and the refutation is the sharpest of the three.** The
full-skew maker removes the vol-targeters' forecastable impact *exactly*,
and the sign leak does not close: bits stay flat at half skew (0.0180 vs
0.0184) and **grow** at full skew (0.0237, higher on 7 of 8 seeds). The leak
was never the vol-targeters' drift alone — DESIGN18's original attribution
is overturned. It lives distributed across ALL the state-riding flows
(chartist momentum, fundamentalist reversion, the one-lag maker's partial
absorption), and deleting the spiral's impact just strips away the wildness
that was masking them: E1 breaks (ac1 +0.04 → −0.26; with the spiral gone,
the liquidity provider's reversion dominates), and the newly-Gaussian
returns make the remaining structure *easier* to detect. **D4-2 REFUTED at
the theory case**: the maker does not neutralize only the forecastable mean
— in this market the forecastable flow IS the wildness generator, so full
absorption kills fat tails (kurt 8.8 → 3.0), the leverage effect (−0.125 →
−0.008), crash asymmetry (tail ratio 40 → 1.1), and vol clustering
(ac1|r| 0.38 → 0.06) in one stroke. Half skew regresses too (3/10), so the
pre-registered contingent pass fired: the 6-candidate ladder came back flat
at 5/10 for every λ ≤ 0.30, and the pre-declared weakest-skew tie-break
picked λ=0.05 — the DECA2/DECA3 selection pattern a third time, now for a
pricing rule. Read once on the eval seeds: 5/10, failing exactly FCVM's
five events (D4-3: the residual failure set is unmoved). The battery pays
for the least rationality at every opportunity, in every agent class.

**THE CLOSURE CLAUSE FIRES.** Per the pre-registration: the 5/10 ceiling is
declared **STRUCTURAL** for flow-based minimal markets with
boundedly-rational agents of every class here considered, and the DESIGN8
line **CLOSES** — no DECATHLON-5. The three refutations compose into one
theorem-shaped statement. In this model class the forecastable flow
component and the wild one-sided facts are *the same object*: (1) an agent
who trades against the flow re-leaks it one derivative earlier (DECA2);
(2) stacking such agents to the fixed point of mutual anticipation is
algebraically one stronger such agent and re-leaks harder (DECA3); (3) a
price-setter who absorbs the flow's impact exactly — the rational-
expectations limit for this channel, verified to the identity — can only
close the leak by deleting the de-leveraging dynamics that generate the
tails, the leverage effect, and the crash asymmetry, scoring 1/10 (DECA4).
Efficiency-in-signs and wildness are not separate dials: in a market moved
by state-riding flows they are jointly produced, and no bolt-on layer of
rationality — trading, iterated, or price-setting — can buy the five
missing events (E3 E4 E7 E8 E9). What the minimal market lacks is not a
smarter agent but a different *kind* of memory: the long-memory clock and
the coupling arrow live upstream of the flows, in whatever generates them —
which is where any successor program would have to begin.

## KRONOS-DECATHLON-ADDENDA — calibration audit and power addenda (DESIGN24)

Five measurement addenda to the closed DECATHLON line, registered in
[DESIGN24](design/DESIGN24.md) and driven by the paper's review notes. No new
mechanism hypotheses; no Sharpe-ledger entries.

**A0 — the DECA2 tuning grid, exported.** The §3 mechanism numbers in the
paper (AC1 −0.09 → −0.35, kurt 8.8 → 4.6, bits 0.039 at kA=1) traced to this
file's DECATHLON-2 narrative, not to JSON. The frozen DESIGN18 grid (18
settings × tuning seeds 900–903) was re-run with per-setting stat export
(`decathlon2.json tuning_grid_stats`). **Every narrative number reproduces
exactly**: ac1 −0.090 at the frozen setting → −0.349 at kA=1/capA=0.05;
kurt 8.79 (control) → 4.57 at the grid's most capitalized settings; max
bits 0.0390, at kA=1. The tie structure of the registered pass also
reproduces (all six kA=0.25 settings at 5/10, plus (0.5, 0.01, 0.001);
first shot 4/10). The paper's number checker now asserts all of it;
narrative skips 4 → 1 (the last closes with A1).

**A1 — the 10/10 anchor audited on six more indices; the prediction FAILED
and the failure is the finding.** Registered list (no swaps): QQQ, DIA, IWM
+ the transfer study's local index ETFs. Prediction ≥9/10 each. Result:
**DIA 10/10**, QQQ 8/10 (E7 E8), IWM 8/10 (E8 E10), **1306.T 6/10, EXW1.DE
7/10, 2800.HK 5/10** — non-US single indices miss the clock-structure and
sign events (E7/E8/E9 recur). A post-run hygiene probe (recorded in
DESIGN24) rules out union-calendar padding: native-calendar re-runs score
the same or lower. Verdict: the battery's absolute anchor extends across
the large-cap US complex but NOT across venues — the thresholds are
US-calibrated. This lands in the paper as a measured scope boundary
(appendix table), consistent with TRANSFER's mechanism-universal /
calibration-local split. Bonus: the GJR-GARCH clock reference is now
executable (`battery_audit.json gjr_clock`: median AC8 0.034, max 0.086,
every seed below the 0.12 bar) — checker narrative skips 1 → 0.

**A2 — the one-layer E9 step is statistically flat at 32 seeds.** The
K0-vs-K1 paired comparison (DECA3's 0.0184 → 0.0200 medians, 4–4 at 8
seeds) was extended once, under a fixed pre-registered budget, to seeds
100–131. Result: K1 > K0 on 19/32 seeds, 32-seed medians 0.0195 vs 0.0194,
two-sided Wilcoxon **p = 0.57** (primary), sign test p = 0.38 — the
one-layer step is a point estimate inside seed noise, exactly as the paper
disclosed. Only the depth trend (K=5's rise, 7/8 paired seeds) is licensed,
and the paper now says so with the test attached
(`decathlon3.json k01_extension`; first 8 seeds reproduce the published
per-seed bits exactly — asserted at run time). F3's per-seed scatter now
shows all 32 seeds at K∈{0,1}.

**A3 — every battery score now carries a formal SE, and all are < 0.5
events.** Seed-level bootstrap (resample the 8 evaluation seeds 2000×,
recompute the majority-vote score, SD over resamples;
`research/score_se.json`). Every published configuration's per-seed event
matrix reproduces its published score exactly (asserted at run time). SE
range **0.00–0.49**; largest: F 0.49, K5-frozen 0.49, FCVMH 0.48 — the
knife-edge configs; the paper's headline rows are tight (FCVM 0.18, FCVM+A
0.03, Q1.0 0.34). The paper's tables now print ± beside every simulated
score and §2's "no formal SE" caveat is replaced by the measurement.

**A4 — the FX–crypto edge is T-bound: widening the universe cannot certify
it, and the paper now argues why.** Certification arithmetic from the
stored vertices: z ≥ 2 needs the crypto sampling SD down from 0.0158 to
0.0099 (1.59×); block-bootstrap SDs scale ~1/√T, so history alone needs
~21.7 years vs the 8.6 that exist. The registered widening (10 → 17 majors:
+TRX, XMR, EOS, NEO, DASH, ZEC, BAT; ATOM excluded by the pre-declared
history rule; range audit min 99.81%, panel start preserved) measured the
cross-section's contribution: SD 0.0158 → **0.0161** (no reduction — coins
share vol events), pooled leverage +0.026 (14/17 positive), z vs FX 1.44 →
**1.16**, z vs equities 3.71 (equity edge survives). Verdict: the
FX–crypto edge is certifiable only by accrual of history (~2039 at these
point estimates); §7 now argues this as a bound in the body
(`research/crypto_wide.json`; crypto.json's registered 10-coin vertex
untouched).

## KRONOS-DECATHLON-R — referee-driven robustness and attribution

Three independent referee reports on the DECATHLON paper returned
major-revision verdicts on the content: a depth/strength confound in the
K-ladder, an AC1 confound in the E9 statistic (corr(AC1, bits) = −0.89
across the archived grid), 8-seed power on the two surviving "leak grows"
comparisons, wildness ≡ forecastable flow by construction, a market never
re-equilibrated around the added rationality, and integer scores on
marginal thresholds. All six were answered under one registration
([DESIGN25](design/DESIGN25.md): hypotheses, budgets — 272 battery runs +
64 non-battery sims, held exactly — and decision rules fixed before any
run; gate **X36** licenses the new whitened-MI estimator on an analytic
AR(1) world before any measurement; `research/robustness.json`). The
DESIGN8 closure clause stays closed: this is attribution and robustness of
existing results, not a new attempt on the ceiling. The verdicts, stated
as which claim survives:

**The published inversion is DEAD.** Two independent executions:

- *R1 (matched strength).* The published K-ladder compared depth at
  different effective strengths (1−(1−kA)^K). Holding effective strength
  at 0.25 exactly — K=1 with kA=0.25 vs K=5 with per-layer kA=0.0559125 —
  on seeds 100–131, depth-5 leaks *less* than depth-1: medians 0.0176 vs
  0.0194, Wilcoxon p = 0.0028, depth-5 higher on 6/32 seeds. (Realized
  strengths, caps included: 0.2237 depth-1 vs 0.2500 depth-5 — the
  depth-5 arm ran slightly *stronger* and still leaked less.) The K-axis
  of the published Figure 3 was a strength axis (grid Spearman
  ρ(kA, bits) = 0.892). "Deeper anticipation grows the sign leak" is dead
  as a depth attribution.
- *R2 (E9 attribution).* The battery's E9 conditions on sign(r_t), so
  induced one-lag reversal is mechanically scored as sign information —
  and that is what the rises were. Control FCVM's leak is *not* linear:
  AR(1)-whitened bits 0.0197 ≈ raw 0.0184, significant 8/8. Every
  rationality layer **converts** the leak: whitened (nonlinear) bits fall
  monotonically 0.0197 → 0.0112 (K1) → 0.0038 (K5) / 0.0036 (Q1.0) while
  the sign_t-alone component rises 0.0101 → 0.0220 / 0.0206 and AC1 is
  driven to −0.25. Under whitening the published rises don't just vanish,
  they reverse (whitened arm−control differences negative on 8/8 seeds,
  p = 0.0078, all four arms); the sign-component share of the raw rise
  exceeds 100% (2.21 at K5, 1.84 at Q1.0); conditional MI given sign_t
  falls in every arm. Per the pre-registered rule: **"the market
  re-creates sign information in price space" is WITHDRAWN.**

**The rises are real measurements of the wrong thing (R3).** The 32-seed
extensions (A2 protocol) settle the power question the referees raised:
K5-frozen 0.0258 vs control 0.0195, 28/32 seeds, Wilcoxon p < 1e-4; Q1.0
0.0239, 26/32, p < 1e-4. The 7-of-8 claims were not noise — the raw
statistic robustly rises. Composed with R2, what it robustly measures is
E1-breakage: intervention-induced reversal, not information.

**What survives is sharper than what died.** The leak never closes:
whitened bits remain significant in *every* configuration (8/8 seeds
everywhere except the half-skew maker's 7/8; 39/40 config-seed pairs),
floor ≈ 0.0033 — even for the exact-absorption maker. The correct
mechanism statement, replacing the inversion: **bolt-on rationality
converts a genuine multi-day sign leak into one-lag microstructure
reversal — absorbing most of it, never closing it — and pays for the
conversion with the wild facts.** The conversion is monotone in
intervention strength and operator-independent (trading layers and the
pricing rule behave identically).

**Joint production survives, scoped (R4).** With a second wildness source
— Student-t(3) fundamental innovations, scale fixed by one registered
calibration shot (variance-matching won: median kurt 8.82 vs FCVM's 8.79)
— the control FCVM-T3 sits at 5/10 failing exactly FCVM's five events,
and full absorption still deletes the wildness: FCVM-T3+Q1.0 scores 1/10,
kurt 3.06, leak persisting at 0.0229 bits. The t-tails die because the
fundamentalist channel is a structural tail filter (kF = 0.15 spreads a
V-jump over ~7 days; the calibration ladder is non-monotone — larger t3
scales *lower* total kurtosis). So the claim is scoped honestly: joint
production is structural to *flow-generated* wildness; whether efficiency
and wildness are separately purchasable given a genuinely absorption-proof
exogenous wildness source is untested by this design and would need a
different injection point (e.g. heavy-tailed noise-trader flow).

**The ceiling survives re-equilibration (R5).** Re-tuning kM (6
candidates, tuning seeds 900–903, least-re-equilibration tie-break)
alongside each rationality layer: the K1 arm keeps kM = 0.30 (the frozen
value) and stays 5/10 on eval with FCVM's failure set; the Q1.0 arm picks
kM = 0.10 and scores **2/10** (E1, E6) — while its direction bits collapse
to median 0.0016 (0.0007–0.0032 per seed, still E9-significant). That
world is the program's cleanest joint-production exhibit: adapted
liquidity plus exact absorption gets within a hair of sign-efficiency and
the price is every wild fact at once. "Bolt-on rationality fails" is not
frozen-balance artifact — at least not through the liquidity channel.

**The integer rhetoric survives threshold perturbation (R6).** All 12
numeric thresholds perturbed ±10%/±20% one at a time (E9 is a permutation
test — no threshold to perturb; E8's significance flag likewise fixed),
scores rescored from per-seed statistics (8 configs reproduced by one
asserted deterministic rerun each). Under all 48 perturbations: FCVM
remains the maximum simulated score, its failure set never changes, GBM
stays 3/10, SPY stays 10/10 at ±10% (9/10 only at E8-ratio −20%).
Headline rows are frozen at ±10% (FCVM 5, FCVM+A 5, K5-tuned 5, Q-tuned
5, FV 5, FCV 5); the knife edges live in non-headline rows and are named
(Q0.5, FCVMH, K5-frozen; full bands in the JSON).

**Net effect on the published paper** (edits belong to the paper pass, not
this study): the abstract's "deeper anticipation grows the sign leak" and
the "re-created in price space" reading must go; Figure 3's rising curve
is an artifact curve; the surviving paper is about *conversion* (leak →
reversal, measured cleanly by the whitened decomposition), *non-closure*
(significant whitened floor everywhere), *joint production of
sign-efficiency and flow-generated wildness* (now demonstrated three
independent ways, including the near-closure 2/10 world), and a ceiling
that is robust to thresholds and to liquidity re-equilibration. That is a
different — and better-supported — headline than the one the referees
struck down.

## KRONOS-DECATHLON-R2 — the follow-up program (whitening order, power, real benchmarks, orientation)

*Pre-registered as [DESIGN26](design/DESIGN26.md) (W1–W4) in response to the
four-finding experimental residue of the 2026-09-08 adversarial referee panel;
estimator licensed by gate X37 before any response variable was read; every
simulation an asserted regeneration (assert-then-measure), zero unasserted
new runs. Results in `research/robustness2.json`.*

**W1 — the AR(p) whitening ladder.** The lag-1 license question is settled
in both directions at once:

| config | AR(1) whitened | AR(5) | AR(21) |
|---|---|---|---|
| FCVM (control) | 0.0197 (8/8) | 0.0187 (8/8) | **0.0183 (8/8)** |
| K=1 | 0.0112 (8/8) | 0.0104 (8/8) | 0.0098 (8/8) |
| K=5 (frozen) | 0.0038 (8/8) | 0.0021 (8/8) | 0.0026 (7/8) |
| Q0.5 | 0.0033 (7/8) | 0.0033 (7/8) | 0.0032 (8/8) |
| Q1.0 (exact absorption) | 0.0036 (8/8) | **0.0005 (3/8)** | **0.0001 (2/8)** |

The **control's leak survives AR(21) whitening essentially undiminished**
(0.0197 → 0.0183, 8/8) — it is genuinely not linear at any horizon ≤ 21
days, and the conversion reading strengthens. But the registered kill
criterion **fires for the exact-absorption floor**: under AR(21), Q1.0's
residue is 0.0001 bits, significant on 2/8 seeds. The published "never
closes" floor at exact absorption was substantially **longer-lag linear
structure** that the lag-1 filter could not see. Licensed composite: added
rationality converts a genuinely nonlinear leak into *linear* structure
(one-lag reversal plus longer-lag components), and under exact absorption
the beyond-linear residue is statistically indistinguishable from zero.
(Gate X37d bounds the filter's own appetite: on a ground-truth nonlinear
drift channel AR(21) retains 0.31–0.47 of the bits while preserving
significance — Q1.0's retention of 0.03 is far below that boundary, so
this is structure removed, not filter over-absorption.)

**W2 — whitened power at 32 seeds.** Both whitened falls stand: K5-frozen
0.0031 and Q1.0 0.0028 against the control's 0.0210, above control on
**0 of 32 seeds** in each arm (Wilcoxon p at the 4-dp display floor,
0.0000). The eight-seed-floor limitation on the conversion reading is
retired.

**W3 — real-data benchmark and matched-T closure.** SPY (T = 4129): raw
0.0029, insignificant; AR(21)-whitened 0.0006, insignificant. DIA: 0.0014 /
0.0010, both insignificant — the real market carries no leak at either
filter, so the fig:bits benchmark line survives as drawn. At the real
market's observation length (last 4100 observations per seed): Q0.5 and
Q1.0 stay raw-significant 8/8 (the reversal carries the raw statistic),
but the **re-equilibrated R5 world is E9-significant on only 3/8 seeds —
indistinguishable from closure at the length at which SPY is certified
information-free**. "Never closes" was a T = 6000 statement; at matched T
it does not hold for the model's best world.

**W4 — orientation-normalized FX leverage.** Re-signing every pair so the
risk-class currency is the base (registered map; CAD=X and MXN=X flipped;
USDCHF, USDJPY, EURGBP excluded as same-class), the pooled cohort moves
from +0.005 ± 0.009 (z = 0.56, the published zero) to **−0.0219 ± 0.0066
(z = −3.30)** over 10 pairs. The FX vertex hosts **one signed
flight-to-quality flow**; the market-convention zero is an orientation
average of a real directional flow, not the absence of one. The
market-convention statement ("no venue-wide de-risking flow in
market-convention returns") survives; the "no directional volatility
flows" reading is dead.

**Composed verdict (per the registered rules):** the title's "cannot close
it" clause is dead as an unqualified claim — two registered triggers fired
(the AR(21) floor at exact absorption; the matched-T verdict on the R5
world). What survives is sharper and matches the joint-production spine of
the programme: **added rationality converts the nonlinear sign leak into
linear microstructure structure, and closing the leak — which exact
absorption and re-equilibrated liquidity approach to within statistical
zero — costs every amplitude fact.** The conversion claim itself is
strengthened (the control's leak is nonlinear through lag 21; the falls
hold at 32 seeds).

## KRONOS-TRADE — the deployable system

`run_trade.py` turns the findings into trading software. The design is dictated
by the research, not by hope:

- **No daily direction timing** (BITS: that channel is closed). The alpha comes
  only from the **forecastable** channel.
- **HAR volatility forecasting drives position sizing** — *forecast*-vol
  targeting (size ahead of vol) rather than reacting to trailing realized vol.
- **Regime-gated risk-parity core** (HMM-3 filtered → shrunk-cov HRP →
  Black-Litterman tilt), the best-Sharpe configuration from the research.
- **Mechanical crash control** (drawdown throttle + CVaR cap), because CRITICAL
  proved crashes are unforecastable — you can't predict them, only de-risk.

**Walk-forward backtest (net of costs), 2013–2026** (post-DESIGN15 throttle
fix; no leverage, per this system's own pre-registration):

| Strategy | CAGR | Sharpe | MaxDD | CVaR95 |
|---|---|---|---|---|
| **KRONOS-TRADE (forecast-vol)** | 9.3% | **1.05** | **−16.5%** | 1.31% |
| Realized-vol control | 9.0% | 1.01 | −16.7% | 1.34% |
| SPY (buy & hold) | 15.0% | 0.91 | −33.7% | 2.55% |
| Equal-weight | 16.6% | 1.10 | −30.5% | 2.24% |

**Verdict (honest, as the research demands):** forecast-vol targeting beats the
realized-vol control (the magnitude channel *is* the edge); the system matches
SPY's risk-adjusted return at **less than half the drawdown**; and it **does
not** beat SPY on CAGR — stated plainly. Gate-verified causal (X23: exact
truncation-invariance), and it ships a live `recommend()` for today's weights.

## KRONOS-TRANSFER — does market structure cross borders?

Every law above was measured on ONE universe: 48 US tickers. If those laws are
properties of *markets*, they must reappear — with the same values — in markets
that share none of our tickers, currencies, or trading hours. Two pillars, both
pure reuse of validated machinery on three foreign universes (Japan, Europe,
Asia-EM; locally-listed large caps, one timezone block each). Gate X24 proves
the transfer test exonerates identical mechanisms and convicts different ones.

**Pillar 1 — the 7-law battery across space** (CONSTANTS machinery, but
cross-*universe* instead of cross-era):

| Law | US | Japan | Europe | Asia-EM | Verdict |
|---|---|---|---|---|---|
| fat tails (kurt) | 13.1 | 8.9 | 11.3 | 8.4 | **TRANSFERS** |
| one-clock kurtosis | 3.44 | 3.35 | 3.55 | 3.77 | universe-specific* |
| leverage effect | −0.047 | −0.039 | −0.046 | −0.030 | **TRANSFERS** |
| roughness H | 0.069 | 0.015 | 0.055 | 0.048 | universe-specific |
| branching (raw) | 0.69 | 0.58 | 0.73 | 0.63 | **TRANSFERS** |
| branching (deformed) | 0.24 | 0.46 | 0.80 | 0.32 | universe-specific |
| clock commonality | 0.69 | 0.90 | 0.67 | 0.41 | universe-specific |

\*the deformed kurtosis sits in **[3.3, 3.8] in all four markets** — the
one-clock *collapse* holds everywhere; only its exact value is
market-dependent.

**Pillar 2 — the frozen system**, US-tuned, zero re-tuning, on each foreign
market:

| Market | KRONOS Sharpe | index Sharpe | KRONOS MaxDD | index MaxDD |
|---|---|---|---|---|
| US | 0.95 | 0.91 | **−14%** | −34% |
| Japan | 0.83 | 0.79 | **−20%** | −33% |
| Europe | 0.67 | 0.59 | **−22%** | −38% |
| Asia-EM | 0.93 | 0.30 | **−18%** | −49% |

**Verdict — a clean split.** **TR1 fails** (only 3/7 laws transfer as exact
point values). **TR2 holds everywhere**: the frozen system keeps a positive
Sharpe *and* a shallower drawdown than the local index in every foreign market.
Mechanism is universal (fat tails, leverage, near-criticality, the one-clock
collapse all reappear); calibration is local (H, commonality, deformed
branching differ). The honest transferable claim is **risk control, not
alpha** — and it survives contact with markets it was never tuned on.

**Rerun on the shipped book (2026-10-13).** The figures above were produced by
the system *before* the drawdown-throttle fix (unlevered, HRP + BL). The study
was rerun on the shipped book — 1/N backbone, the licensed overlay with
leverage up to 1.5× financed at 3.5%, and the pairs sleeve, every setting frozen
from the US — on foreign panels now committed under `data/pinned/` (SHA-256
verified, gate X39). The US leg reproduces `research/momtilt.json` exactly.

| Market | KRONOS Sharpe | Equal-weight | Index | KRONOS MaxDD | Equal-weight | Index |
|---|---|---|---|---|---|---|
| Japan | 0.78 | 0.95 | 0.79 | −15.6% | −29.4% | −32.7% |
| Europe | 0.47 | 0.71 | 0.59 | −17.4% | −37.4% | −38.5% |
| Asia-EM | 0.78 | 0.96 | 0.30 | −22.1% | −29.0% | −49.4% |

TR2a (positive Sharpe everywhere) and TR2b (shallower drawdown than the local
index everywhere) still pass. But out of sample the shipped book loses to
equal-weight on Sharpe in every foreign market, loses to the index in Japan
and Europe,
and is weaker abroad than the pre-fix system was (0.83 / 0.67 / 0.93). The
in-sample gain from the throttle fix, leverage and the 1/N backbone did not
transfer; what transfers is drawdown control. A plausible but untested cause is
leverage financed at a US rate in lower-return markets — an input to the next
registered program, not a conclusion. This rerun evaluates the already-shipped
system on new data and charges no trial.

## KRONOS-CRYPTO — do the laws survive outside equities?

TRANSFER showed the laws reappear across equity markets that all share one
microstructure. Crypto breaks four equity assumptions at once — 24/7 (no
overnight gap), retail-momentum flow, no financial leverage, no close auction —
so it is the sharpest test of whether the laws are properties of *markets* or of
the *equity* microstructure. The same 7-law battery, run on 10 majors (BTC, ETH,
XRP, LTC, BCH, ADA, DOGE, LINK, XLM, ETC; Yahoo daily OHLC 2017–2026, 100% of
days with a real intraday range so Garman-Klass is valid), placed beside the
four equity universes from TRANSFER.

| Law | equity cohort | **crypto** | vs equities |
|---|---|---|---|
| fat tails (kurt) | 8.4 – 13.1 | **16.6** | differs (fatter) |
| one-clock kurtosis | 3.3 – 3.8 | **4.5** | differs (but still collapsed) |
| **leverage effect** | **−0.03 to −0.05** | **+0.031** | **differs — SIGN FLIPS** |
| roughness H | 0.015 – 0.069 | 0.077 | differs (mildly) |
| branching (raw) | 0.58 – 0.73 | 0.687 | **transfers** |
| branching (deformed) | 0.24 – 0.80 | 0.20 | differs |
| clock commonality | 0.41 – 0.90 | 0.795 | differs (high, as expected) |

**The pre-registered scorecard:**

- **C1 — the One-Clock law survives. ✓** Raw kurtosis 16.6 collapses to a
  deformed 4.5 after vol-standardization. The *collapse* is universal — crypto
  returns are conditionally ~Gaussian given their own vol path, just like
  equities/bonds/gold — even though the floor (4.5) sits a little above the
  equity ~3.5.
- **C2 — the leverage effect INVERTS. ✓ (the headline)** Crypto's leverage
  effect is **+0.031**, *positive*, versus the equity cohort's **−0.041**
  (z = 4.06). **8 of the 10 coins individually flip to positive** — only BTC
  (−0.043) and ETH (−0.019) keep the equity-style negative sign; the
  retail/meme end (DOGE +0.078, XLM +0.059, ADA +0.042) is most inverted. A law
  that held across every equity market, bonds, and gold **reverses sign** under
  crypto's microstructure. Mechanistically consistent: no financial leverage,
  no institutional de-risking cascade, and a retail FOMO dynamic where *rallies*
  (not crashes) spike volatility.
- **C3 — more reflexive? ✗ refuted.** Raw branching 0.687 ≈ the equity median
  0.659 (not significant) — crypto is **not** meaningfully more self-exciting.
  And it *still* collapses to 0.20 after vol-deformation, so REFLEX's finding
  (the market's apparent near-criticality is mostly a volatility-clustering
  illusion) is **asset-class-universal** too.
- **C4 — fatter raw tails. ✓** Kurtosis 16.6 vs the equity median 10.1.

**Verdict.** The mechanism is remarkably portable — the one-clock collapse,
near-critical branching and its vol-clustering illusion, roughness, and fat
tails all reappear in a market that shares none of equities' plumbing. But the
**leverage effect is not a market universal at all; it is a property of the
equity microstructure**, and it cleanly inverts where that microstructure is
absent. Gate X26 licenses the sign reading: on synthetic worlds with a known
leverage sign (equity-negative, inverted-positive, symmetric-zero), the
estimator recovers each with wide separation, so the crypto inversion is a real
property of the data, not an artifact.

## KRONOS-EDGE — fixing the engine's structural drag

The flagship book posted Sharpe 0.94 at only 6.9% realized vol against a 13%
target — good risk-adjusted, weak CAGR. Rather than tune parameters at the
result, we diagnosed **where the return goes** ([DESIGN15](design/DESIGN15.md),
pre-registered with expectations and kill criteria before the repaired system
was run).

<p align="center">
  <img src="assets/dashboard-edge.png" alt="EDGE dashboard panel — before/after and exposure behavior" width="100%">
</p>

**The diagnosis:**

- The underlying signal book is strong: **Sharpe 1.04 at 10.45% vol** at
  exposure 1. The overlay, not the alpha, was the drag.
- **The drawdown throttle had an inverted sign** — a genuine bug, duplicated in
  both `risk.py` and `trade.py`. `m_dd = 1 + (dd - dd_start)(1-floor)/span`
  with a negative `span` yields **0.50 at the high-water mark** (maximum
  braking at the peak) and **1.0 at −20% drawdown** (brake fully released in a
  crash) — the intended crash insurance, exactly reversed, with the wrong side
  hidden by a `clip(…, 1.0)`. Measured: binding on **93.6% of days**, mean
  multiplier 0.64. The gate suite missed it because no gate tested the
  overlay's *direction* — that gap is now closed by **gate X27**, which pins
  m_dd = 1 at the high-water mark, monotone decline to the floor, vol-target
  attainment, the leverage cap, and financing.
- **Vol targeting couldn't reach its own target**: a 10.45%-vol book, a 13%
  target, and an exposure cap of 1.0 — structurally unreachable. Fixed by
  making the vol multiplier the *lever* (up to `max_exposure = 1.5`, one
  pre-chosen value, not scanned; **3.5%/yr financing charged daily on the
  levered portion**) with the CVaR cap and repaired throttle as *brakes*.

**The result (real data, 2013–2026, net of all costs):**

| Variant | CAGR | Vol | Sharpe | MaxDD | financing |
|---|---|---|---|---|---|
| baseline (bug, cap 1.0) | 6.4% | 6.9% | 0.94 | −14.0% | — |
| **fix-only (cap 1.0)** | 8.8% | 8.7% | **1.02** | −16.4% | — |
| **fix + lever 1.5** | 10.9% | 11.6% | 0.95 | −21.3% | 1.26%/yr |
| SPY | +15.0% | 0.914 | 0.808 | −33.7% | 16.8% |

Every pre-registered expectation landed in its stated range, and both kill
criteria passed: the fix *raised* Sharpe (the inverted throttle was pure drag —
it was systematically de-risking at equity highs), and financing consumed ~37%
of the leverage variant's CAGR gain (under the 50% kill line). The
DESIGN12 TRADE system, which stays unlevered per its own pre-registration,
improved to **Sharpe 1.05 at −16.5% MaxDD** from the throttle fix alone — and
its pre-registered T1 (forecast-vol beats realized-vol targeting) still holds.

**Is the improvement concentrated in one lucky window?** No — split-half
robustness (the reviewer's first question, answered before being asked):

| Variant | 2013–2019 | 2020–2026 |
|---|---|---|
| baseline (bug) | SR 1.37, CAGR +7.6%, DD −8% | SR 0.66, CAGR +5.2%, DD −14% |
| **fix-only** | SR 1.39, CAGR **+11.6%**, DD −11% | SR 0.67, CAGR **+5.9%**, DD −16% |
| **fix + lever 1.5** | SR 1.26, CAGR **+14.4%**, DD −14% | SR 0.64, CAGR **+7.2%**, DD −21% |

*(All EDGE tables are reproducible artifacts: `run_research.py edge` rebuilds
the baseline row from the legacy overlay — kept inline, clearly labeled — and
writes `research/edge.json`, which also feeds the dashboard's EDGE panel.)*

The fix adds CAGR in *both* halves at flat Sharpe, with the larger gain in the
calm 2013–2019 half — exactly what the mechanism predicts, since calm markets
spend the most time at high-water marks, where the inverted throttle braked
hardest. Leverage adds CAGR in both halves at a modest, consistent Sharpe
cost. (Both halves also show every variant's Sharpe falling H1 → H2 alongside
SPY's 1.13 → 0.83 — the era got harder for everyone; no variant escapes it.)

**Does the levered overlay behave sensibly in stress?** Verified on the real
book rather than assumed — exposure is regime-monotone and crisis-responsive:

| Where | mean exposure | detail |
|---|---|---|
| Bull regime | 1.48 | levered ~always |
| Volatile regime | 1.34 | levered 89% of days |
| Bear regime | 1.09 | levered **63%** of days |
| COVID crash (Feb–Apr 2020) | **0.53** | min 0.11 — the repaired throttle + vol lever cut hard |
| 2022 bear | 1.01 | min 0.37 |
| SPY in >10% drawdown | 0.88 | vs 1.37 otherwise |

The number worth staring at is the honest one: the book stays levered on 63%
of Bear-*labeled* days. That is by construction — the lever reads the *book's
own* trailing vol (which runs cool thanks to the defensive HRP tilt), not the
market's regime label, and the brakes react to the book's own drawdown/CVaR.
Outcomes stay well inside SPY (MaxDD −21.3% vs −33.7%; CVaR95 1.76% vs 2.55%),
and when stress actually reaches the book (COVID) the overlay cuts to 0.11.
A regime-conditional exposure cap is a plausible refinement — but it would be
a new trial with new selection risk, so it is noted here rather than fitted.

**Trial accounting:** exactly two variants were run and both are reported
above; the ledger grew 179 → 181 and the deflated Sharpe was recomputed:
**DSR 0.64** (up from 0.60), PBO unchanged at 0.45. The selection-risk caveat
stands: this is a bug fix plus one structural repair, not a certified edge.

**The meta-lesson** is the project's thesis in miniature: the "mediocre"
backtest was not weak alpha but a *sign error the test suite had no gate for*.
The fix came with the missing gate (X27), the change was pre-registered with
kill criteria, the trial ledger was charged, and the old numbers remain in the
table above. That is what "optimizing a backtest" should look like.

## KRONOS-FX — the third vertex of the microstructure triangle

CRYPTO left the leverage-effect story half-told: equities (financial leverage
+ institutional de-risking) sit at **−0.04**, crypto (neither, plus retail
FOMO) at **+0.03**. FX is the vertex with *neither ingredient and no FOMO
either* — an institutional dealer market where a currency is not a levered
claim on anything — so [DESIGN17](design/DESIGN17.md) pre-registered
**leverage ≈ 0** with numeric criteria, which would make the effect a monotone
function of microstructure rather than a binary. The same 7-law battery on
**13 liquid crosses** (12 majors + USDMXN as the declared EM stress case;
Yahoo daily OHLC **2010–2026 — the same span as the equity universes**),
placed beside the four equity universes from TRANSFER and crypto from CRYPTO.

**Data quality, screened before design lock-in:** Yahoo FX bars sometimes
carry fake ranges (high==low, or range pinned to |close−open|), which would
invalidate Garman-Klass. Measured per pair over ~4,275 days: real-range
fraction **99.88%–100.00%** — all 13 pass the pre-declared >95% bar, none
dropped. The same screen now runs inside `load_fx` and raises if fewer than
8 pairs survive: the study fails loudly rather than silently degrading to a
different estimator.

| Law | equity cohort | crypto | **FX** | verdict |
|---|---|---|---|---|
| fat tails (kurt) | 8.4 – 13.1 | 16.6 | **7.6** | mildest of all six universes |
| one-clock kurtosis | 3.3 – 3.8 | 4.5 | **2.68** | deepest collapse measured |
| **leverage effect** | **−0.03 to −0.05** | **+0.031** | **+0.005** | **statistically zero** |
| roughness H | 0.015 – 0.069 | 0.077 | 0.052 | inside the equity range |
| branching (raw) | 0.58 – 0.73 | 0.687 | 0.769 | **transfers** (all six) |
| branching (deformed) | 0.24 – 0.80 | 0.20 | 0.20 | collapses, ties crypto |
| clock commonality | 0.41 – 0.90 | 0.795 | 0.558 | inside the equity range |

**The leverage triangle** (the point of the study):

| | equity cohort | **FX** | crypto |
|---|---|---|---|
| leverage | −0.0405 ± 0.0079 | **+0.005 ± 0.009** | +0.031 ± 0.016 |
| z vs 0 | ≈ −5 | **0.56** | 1.96 |
| z vs FX | 3.89 | — | 1.44 |
| pairs/coins positive | 0/4 markets | **7/13** | 8/10 |

**The pre-registered scorecard:**

- **F1 — the One-Clock law survives. ✓** Raw kurtosis 7.6 collapses to a
  deformed **2.68** — the deepest gaussianization of any universe measured,
  below even the equity ~3.5 floor. Six universes in, the collapse has not
  failed once.
- **F2 — FX leverage is the zero midpoint. ✗ as pre-registered (2 of 3
  criteria pass).** The honest split: FX leverage **is** statistically zero
  (+0.005, z vs 0 = 0.56; 7 of 13 pairs positive — the symmetric scatter the
  design predicted) and **is** separable from every equity market (one-sided
  z = 3.89 ≫ 1.645). The failed criterion is separation from *crypto*:
  z = 1.44 < 1.645 — exactly the test DESIGN17 flagged in advance as barely
  passable even under a true zero, because crypto's own sampling SD (0.016)
  dominates the denominator. So the triangle is **monotone in point estimates**
  (−0.041 < +0.005 < +0.031) and its *equity edge is statistically resolved*
  (both FX and crypto reject equity-style leverage), but the FX–crypto edge is
  not — and crypto itself clears zero at only z ≈ 1.96, so "crypto genuinely
  positive above an FX zero" remains an ordering of point estimates, not a
  certified separation. Tightening it needs a longer crypto history, not a
  different test.
- **F3 — milder tails than equities. ✓** Pooled kurtosis 7.6 sits below the
  equity cohort minimum 8.4 (pass bar), let alone the median 10.1 (kill bar) —
  with the SNB CHF event *in* the sample and deliberately preserved by the
  25% tail-preserving clip.

**What the per-pair spread is made of.** The residual scatter around zero
lies exactly on the safe-haven/carry axis DESIGN17 declared for
interpretation: the three most negative pairs are all yen crosses (AUDJPY
−0.046, GBPJPY −0.024, EURJPY −0.022 — yen strength *is* risk-off, so
"down → vol up" is flight-to-quality wearing leverage's clothes), and the
most positive is USDMXN (+0.075 — peso *weakness* is risk-off, same flow,
opposite quote orientation). The sign tracks each pair's flight-to-quality
direction, not any balance-sheet channel, and the median across pairs is
zero. One declared expectation missed in the other direction: clock
commonality came in at 0.558, *below* the equity median (0.68) despite the
mechanically shared currency legs — the crosses' vol clocks are more
independent than arithmetic suggested.

**Verdict.** The leverage effect is now measured at all three vertices:
**equity −0.04, FX ~0.00, crypto +0.03**, ordered exactly as the
microstructure story predicts — negative where forced de-risking lives, zero
in the institutional market without it, positive where retail FOMO dominates.
What is *certified* is slightly less than what is *suggested*: equity-style
negative leverage is decisively a property of the equity microstructure
(rejected at z ≈ 4 from both other vertices), FX is decisively zero, and the
crypto vertex sits above FX with the right sign but inside one-sided noise
(z = 1.44). The rest of the battery makes the deeper point: one-clock
collapse, near-critical branching (raw n 0.769 — the one law that transfers
across *all six* universes), and its deformation collapse (0.769 → 0.20)
survive their third microstructure unscathed. No new gate was needed — X24
licenses the battery, X26's symmetric world licenses reading a zero as a
zero (spurious-leverage bound |0.04|) — and the one new failure mode, fake
Yahoo ranges, is guarded at runtime.

## KRONOS-EDGE2 — the research-licensed performance program

EDGE fixed what was broken; EDGE2 ([DESIGN16](design/DESIGN16.md)) implements
what the research had already licensed but production never received. Two
pre-registered variants, each with a kill criterion, no scans.

**V1 — the HAR forecast-vol lever (SHIPPED as default).** The lever sized with
*trailing* EWMA vol while the vol lab's decisive finding (HAR beats EWMA,
QLIKE 0.417 vs 0.511, DM −7.1) and TRADE's T1 said *forecast* vol should
drive sizing. Now it does: a causal walk-forward HAR forecast of the book's
own variance (1/5/22-day features, OLS refit every 21 days, exactly
future-truncation-invariant). **Gate X28** pins that the lever inherits HAR's
edge honestly: 11.8% better vol-tracking on a persistent-SV world, a forced
tie on an iid-vol world (no false edge).

| Lever (real data, levered 1.5×, net incl. financing) | CAGR | Sharpe | MaxDD | CVaR95 |
|---|---|---|---|---|
| trailing EWMA (control) | 10.9% | 0.95 | −21.3% | 1.76% |
| **HAR forecast (new default)** | **11.7%** | **1.03** | **−19.4%** | **1.70%** |

Every metric moved the right way at once — the forecast lever de-risks
*ahead* of vol spikes rather than after them, which is why drawdown improved
alongside return. Ledger charged (N=183); **DSR 0.64 → 0.73**; bootstrap
Sharpe CI [0.54, 1.52]; PBO 0.45 unchanged and the selection caveat stands.

**V2 — the Student-t regime engine (SHIPPED as default).** X² proved Gaussian
HMMs hallucinate regimes from fat tails; production still ran the Gaussian.
Now `regime_engine="thmm"` drives the walk-forward with the Student-t HMM —
identical features, refits, hysteresis, causality (**gate X29**: matches the
Gaussian engine on a Gaussian world, beats it on held-out log-score on a t
world, exactly truncation-invariant). Like-for-like on the EWMA lever it
improves Sharpe 0.951 → 0.972 and MaxDD −21.3% → −20.7%; the mechanism is
visible in the relabeling: the engines disagree on 43% of days, almost all
Bear↔Volatile — the t-engine's Volatile state (ν = 4.2) *absorbs* the fat
tails that the Gaussian engine mislabels as Bear (2020 and 2022 being the
longest episodes).

**The joint system (V1+V2, the shipped default):**

| Configuration | CAGR | Sharpe | MaxDD | CVaR95 |
|---|---|---|---|---|
| EDGE baseline (EWMA lever, Gaussian regimes) | 10.9% | 0.95 | −21.3% | 1.76% |
| V1 only (HAR lever) | 11.7% | 1.03 | −19.4% | 1.70% |
| **V1+V2 (HAR lever + t-HMM regimes)** | **12.0%** | **1.05** | **−18.8%** | **1.70%** |

The upgrades stack — they touch different organs (sizing vs labeling). All
three DESIGN16 ledger entries are spent (N=184); DSR 0.73; PBO 0.45 and the
selection caveat stands unchanged.

**Split-half robustness (vs the EDGE baseline, EWMA + Gaussian):**

| Configuration | 2013–2019 | 2020–2026 |
|---|---|---|
| EDGE baseline | SR 1.26, +14.4% | SR 0.64, +7.2% |
| V1 (HAR lever) | SR 1.27, +14.4% | SR **0.78**, +8.8% |
| V1+V2 joint | SR **1.31**, +14.9% | SR 0.78, +8.8% |

Neither variant loses in either era, and the era-concentration is disclosed
rather than averaged away: **V1's edge lives almost entirely in the second
half** — mechanistically coherent, since a forecast lever earns its keep
where vol actually moves (2020, 2022), while calm 2013–2019 gives it little
to forecast — and **V2's increment lives in the first half**. The upgrades
are complementary in time, which is exactly why they stack.

## KRONOS-HARVEST — is the monthly direction channel fully harvested?

BITS left one direction channel open (h = 21: 0.016 bits/day, significant)
and the production system's only market-level direction-bearing state is the
filtered regime label — exposure is direction-blind by design. The orchestrated
question ([DESIGN19](design/DESIGN19.md), a measurement arm charging **zero**
Sharpe-ledger entries): does the regime label already capture the monthly sign
information, or is money left on the table? **Gate X31** proves the harvest-gap
estimator against *enumerated* ground truth: it recovers a planted gap to
within 1% (0.0434 vs true 0.0438 bits), exonerates a sufficient state, and
reads zero on noise.

**Result — HG1 holds: unharvested monthly bits exist.**

| Quantity | bits |
|---|---|
| I(full feature set ; 21d-forward sign) | 0.0252 |
| I(regime label ; 21d-forward sign) | 0.0045 |
| **Harvest gap** | **0.0208** — CI [0.0171, 0.0659], gap-null p95 0.0027 |

The regime label harvests **~18%** of the monthly sign information. Drop-one
attribution: the gap survives removing `sign_t` (0.0224 — daily sign carries
nothing, consistent with BITS's closed daily channel) but collapses to 0.0060
without `mom21` — **21-day market momentum is the dominant unharvested
carrier**, with the vol tercile second (0.0106 without it). In plain terms:
the slow trend information that BITS measured is real, and production uses it
only cross-sectionally, never to time the book.

Caveats stated: overlapping 21-day targets are serially dependent — the CI
comes from a 63-day block bootstrap, and both MIs are permutation-debiased per
draw so composite-code cardinality cannot fake a gap. **What this licenses:**
proposing (not running) a market-timing tilt arm with its own pre-registration,
kill criterion, and Sharpe-ledger entry — beside which PBO 0.45 will be
restated, per the standing rule.

## KRONOS-MOMTILT — harvesting the monthly direction bits

The Sharpe arm HARVEST licensed and the orchestrator cleared
([DESIGN21](design/DESIGN21.md), one ledger entry, tilt form frozen before any
run): a **±15% exposure tilt on the sign of trailing 21-day market momentum**
— moving the unharvested monthly trend bits into the book as market-level
sizing, inside the existing 1.5× cap. **Gate X33** is the mechanism-disappears
test: +0.23 Sharpe on worlds where momentum genuinely predicts sign, an exact
tie on driftless worlds with identical vol dynamics, the cap verified under
extreme tilt (not assumed — an inverted overlay hid in this codebase once),
and bit-exact causality.

**Result (vs the shipped joint system — HAR lever + t-HMM regimes, same data,
same pairs sleeve):**

| Configuration | CAGR | Sharpe | MaxDD | CVaR95 | H1 SR | H2 SR |
|---|---|---|---|---|---|---|
| joint (control) | 12.0% | 1.05 | −18.8% | 1.70% | 1.31 | 0.78 |
| **joint + momtilt (shipped)** | 11.8% | **1.07** | **−17.9%** | **1.65%** | 1.32 | **0.81** |

Both kill criteria pass: Sharpe improves, and **both eras improve** — the
pre-declared honest prior (post-2018 direction-bit decay might kill H2) was
wrong; the H2 gain (+0.032) exceeds H1's. The honest shape: CAGR *falls*
slightly — this is a **defensive** tilt that cuts exposure in downtrends
faster than it adds in uptrends, paying in drawdown and tail risk, not raw
return. Max realized exposure 1.500 exactly — the cap held on real data.

**The bar that matters: DSR 0.73 → 0.75 after charging the ledger (N=185)** —
Sharpe up net of the search. PBO remains **0.45** and is restated here per the
standing rule: the edge over sibling configurations is still not certifiable;
this arm's claim rests on its pre-registration, its mechanism gate, and its
split-half — not on the point estimate alone.

## KRONOS-EWBAR — can any licensed configuration beat 1/N?

Prompted by the owner: equal-weight on the book's own 48 names carries a
higher raw Sharpe (1.10) than the shipped system (1.07). Rather than
reframe, [DESIGN27](design/DESIGN27.md) pre-registered three candidates
from the already-licensed machinery — no grids, one variant each, three
ledger entries — and a decision rule fixed before any run: **WIN iff
excess-over-cash Sharpe ≥ equal-weight's AND MaxDD ≤ 0.85× equal-weight's.**
This study introduces the excess-over-cash convention (FRED DTB3, committed
at `data/dtb3.csv`); raw rf=0 Sharpe is reported alongside. **Gate X38**
licenses the machinery first: EW-backbone identity to 1e-12, exact
causality on target weights, the DTB3 loader and a hand-computed
excess-Sharpe fixture, and the shipped row anchored to `momtilt.json`.

**Result (same days, net of costs and financing; artifact
`research/ewbar.json`):**

| Configuration | CAGR | Sharpe (rf=0) | Sharpe (excess) | MaxDD | Vol |
|---|---|---|---|---|---|
| **EW + shipped overlay (C1)** | **+13.6%** | **1.122** | 0.972 | **−18.7%** | 12.0% |
| EW + overlay, no tilt (C2) | +13.2% | 1.114 | 0.961 | −18.0% | 11.8% |
| shipped @ EW-matched vol (C3) | +12.2% | 1.061 | 0.904 | −19.2% | 11.4% |
| shipped (momtilt, control) | +11.8% | 1.067 | 0.904 | −17.8% | 11.0% |
| equal-weight raw | +16.6% | 1.102 | **0.982** | −29.5% | 15.0% |
| SPY | +15.0% | 0.914 | 0.842 | −33.7% | 16.8% |

**Verdict: FAILURE under the registered rule — stated as such.** The best
candidate, C1, beats equal-weight's raw Sharpe (1.122 vs 1.102) at
**64% of its drawdown**, but its excess-cash Sharpe lands
0.010 below (financing on the levered portion is paid at 3.5% while the
cash benchmark earns less: leverage that only matches cash-adjusted efficiency
cannot clear an excess-Sharpe bar). No candidate wins; per the kill criterion
the line closes with no further variants. (Figures are the corrected run —
see the two measurement fixes below; the verdict did not change.)

**What the failure measured.** The hypothesis held: the HRP+BL construction
was the drag — swapping the backbone to 1/N while keeping the overlay
raises raw Sharpe 1.067 → 1.122 and CAGR +11.8% → +13.6%. The overlay's
value is confirmed as risk control: it converts equal-weight's −29.5%
drawdown into −18.7% at about the same raw Sharpe. The tilt still earns its keep
(C1 vs C2: +0.008 raw, +0.011 excess). Beating 1/N on excess-cash
Sharpe with these names requires a new licensed alpha source, not another
arrangement of the current levers; the intraday dataset lead is named but
unlicensed (needs its own quality gate).

**Ledger: N=185 → 188 (three design27 entries charged); DSR/PBO recomputed
in `research/forensics.json` and restated wherever a Sharpe is quoted.**
Figures are the reproduction on the committed price snapshot (`live/genesis`,
digest-verified), the default data source since 2026-10-13; the verdict is
identical to the first run on the Yahoo cache, two rows moved ≤ 0.002.

**Shipped anyway (owner decision, 2026-10-13).** C1 failed the
registered beat-1/N bar but dominates the prior default on every
performance axis except drawdown depth, so the owner made it the shipped
book (`config.backbone = "ew"`): **Sharpe 1.12 (rf=0) / 0.97 (excess
cash), CAGR +13.6%, MaxDD −18.7%, financing 0.77%/yr; DSR rises to 0.83
at N=188** because the shipped series itself improved. The selection
happened after the registered verdict and is stated as such; it charges
no new trial (C1 was already one of the three). The shipped book no
longer consumes the regime engine — the Student-t HMM, the regime-gated
signals and HRP + Black-Litterman remain as `backbone = "hrp_bl"`, the
control every future construction must beat. The owner's standing
instruction is that this is an interim system: the target is a
materially better one.

## KRONOS-LIVE — the forward ledger, now with realized returns

[DESIGN23](design/DESIGN23.md) put the deployable system (KRONOS-TRADE:
unlevered, forecast-vol targeted) on a daily CI job on 2026-08-17: before
each session it appends the system's target weights to
`live/ledger.jsonl`, computed only from the committed genesis panel plus
append-only daily bars, so every row is reproducible bit for bit (gate X35
covers reproduction, GAP rows and corporate-action re-anchoring).

**Realized returns** (`kronos/live.py:forward_returns`, gate X41, rebuilt
daily into `live/performance.json`): the weights recorded at close t earn
the return over (t, t+1]; holdings drift until the recorded target changes;
trades are costed with the backtest's own cost model; uninvested cash earns
zero. Benchmarks on the same days are SPY and a daily 1/N over the same
48 names. As of 2026-10-12, 35 trading days:

| | Return | Ann. vol | Max DD |
|---|---|---|---|
| KRONOS-TRADE (live weights) | −2.38% | 7.4% | −4.98% |
| SPY | +0.70% | 10.0% | −2.47% |
| Equal-weight (48 names) | −2.25% | 8.2% | −4.77% |

Thirty-five days say nothing about skill; the registered horizon for any
claim is three years. The number exists so that it can be checked, not
celebrated.

**Why every LIVE row says "Bear" while exposure sits at 1.0.** Exposure is
pinned at 1.0 because KRONOS-TRADE is unlevered and its forecast vol
(~7.5%) is below the 10% target, so the vol lever hits its cap. The label
is a naming artifact: the regime engine names its three states by rank
(`kronos/regime.py:_canonicalize` — Bear is simply the state with the
lowest mean), and in the latest walk-forward fit all three states are
bullish — annualized means +23%, +20% and +18% with vols 6.5%, 18% and
11%. The "Bear" state is a +18%, 11%-vol uptrend. Because the label also
selects the live system's signal weights, renaming it mid-test would change
the system under test; a sign-aware label rule is noted for the next
registered revision instead.

**Two measurement bugs, found by the DESIGN28 design panel and fixed
(2026-10-13).** Both were verified in the code before any fix:

1. *Cash accrual.* `kronos.metrics.dtb3_daily` (introduced with DESIGN27)
   credited the T-bill rate ÷ 360 per *trading* day, about 70% of the annual
   rate, so every excess-over-cash Sharpe was overstated. It now converts
   DTB3's bank-discount yield to a money-market yield and accrues it over
   calendar days, using the rate known the day before (2023 accrues 5.15%).
   Gate X38c pins the arithmetic: weekend accrual, a rate step applying the
   next day, and a full-year total; the old formula fails it.
2. *Overlay warmup.* `run_backtest` pads the 762 pre-warmup days with zero
   returns, and the overlay (HAR lever, CVaR and drawdown brakes) was fitted
   on them as if they were history, opening the lever at its cap. The overlay
   now sees only the book's own returns. Gate X42 pins this and shows the
   padded input differs; the old engine fails it. The live ledger's system
   (`kronos/trade.py`) sizes from ex-ante per-asset forecasts and is
   unaffected.

| Row (same days) | Sharpe rf=0 before → after | Excess Sharpe before → after | MaxDD before → after |
|---|---|---|---|
| Shipped (1/N + overlay + tilt) | 1.102 → 1.122 | 1.001 → 0.972 | −19.2% → −18.7% |
| 1/N + overlay, no tilt | 1.083 → 1.114 | 0.981 → 0.961 | −18.5% → −18.0% |
| Prior default (HRP + BL) | 1.068 → 1.067 | 0.956 → 0.904 | −17.9% → −17.8% |
| Equal-weight | 1.102 → 1.102 | 1.020 → 0.982 | −29.5% → −29.5% |
| SPY | 0.914 → 0.914 | 0.842 → 0.808 | −33.7% → −33.7% |

The warmup fix moved the shipped book *up* (its HAR now trains on real
returns throughout); the accrual fix moved every excess figure down by
0.03–0.05. Re-read on the corrected numbers, **DESIGN27's verdict is
unchanged: FAILURE** — the shipped book now beats equal-weight on raw Sharpe
(1.122 vs 1.102) but is 0.010 short on excess-cash Sharpe, the registered
convention. Neither fix is a selection among variants; no trial is charged.

**Platform-independent parsing (2026-10-13).** pandas' default CSV float
parser rounds through `long double`, which is 80-bit on x86-64 and 64-bit on
arm64, so the committed price files parsed to slightly different floats on
CI's Linux runners than on an Apple-silicon laptop (verified under an x86-64
interpreter: default parse digest `97f60ca2…` vs the snapshot's
`d5b73b93…`; the correctly rounded parser reproduces it on both). Every
committed CSV is now parsed with `float_precision="round_trip"` (gate X39h).
The ledger rows written before this change were digested by the x86 cron with
the default parser, so their L1 reproduction is exact only in that original
environment; rows from the next emit on are reproducible on any machine.

**A data hole in the live panel (found 2026-10-13).** The genesis snapshot
ends 2026-06-04 and the first archived daily bar is 2026-08-17, so the live
system read the 74-day gap as a single day's return — median |r| 4.2% per
name (2.7 daily sd), ORCL +38% (13.8 sd). Every LIVE decision since 2026-08-17
used vol and correlation estimates containing that phantom day, so the
realized figures above measure the system on gapped inputs. The registered
repair (DESIGN23 amendment) backfills the missing bars as a logged event,
keeps every earlier row reproducible from the input it actually used, and
re-computes nothing.
*Repaired the same day.* The BACKFILL event (ledger row of 2026-10-13)
appended the 49 missing trading days, level-matched at the raw 2026-08-17 bar
(median factor 1.0029), and re-anchored the genesis history of the 16 names
whose adjustment basis had moved by more than 0.5% since the snapshot was
taken — dividend back-adjustments for the income names (0.6–1.7%) and a
4.6% corporate-action adjustment for HON. The largest gap in the panel is now
a holiday weekend; the repaired June-5 returns match Yahoo's own series within
0.45% (a real tech sell-off: INTC −11.3%, ORCL −9.6%). The panel as recorded
by 2026-10-12 is byte-identical to the pre-repair panel, so every earlier row
still reproduces from the input it used (gate X35f). The realized figures above
are unchanged to 1e-5.

**A second stream for the shipped book (from 2026-10-14).** The ledger above
tracks KRONOS-TRADE; the book the README headlines is different (1/N backbone,
levered overlay, pairs sleeve). `live/shipped_ledger.jsonl` now records that
book's decision before each session — exposure, equity holdings, pair legs,
the next day's trading cost and financing — computed from the same archived
bars. Gate X43 replays such decisions on a synthetic panel with planted pairs
and requires them to reproduce the backtest's net returns to 1e-12 (achieved:
7e-18 over 40 days spanning a rebalance and open pair positions), so this
stream measures the headlined system and nothing else. Its first decision is
the close of 2026-10-13; no decision is back-dated.

**Scheduler misses, late decisions and a scoring fix (DESIGN23 amendment,
2026-12-30).**

*What the audit of 2026-08-17 .. 2026-12-29 found.*
- **10 of 94 sessions missed (10.6%).** That is above the 10% line of the
  registered scheduler kill criterion. The criterion is judged on the first
  month, where 0 of 22 sessions were missed, so it did not fire.
- **Every miss reported success.** The emit kept only Yahoo's newest bar, so
  a session it skipped was never fetched again.
- **23 of 84 decisions were recorded after their credited session had
  closed.** 22 used no later data.
- **Two bars were archived mid-session** (2026-12-02 and 2026-12-15).
- **A missing price counted as a 0% return.** Under pandas 3 that also zeroed
  the following day; SPY lost 2026-11-10 and 2026-11-11.

*What changes from the next emit.*
- Every completed session is archived.
- A skipped session is filled in later as a `CATCHUP` row, with no decision
  and holdings carried.
- A decision recorded after the next open is `LATE` and earns nothing.
- Each row carries a timestamp.
- The emit runs three times a night.
- Any miss turns the run red.
- No existing ledger row changes.

*Restated.* Scoring now carries a missing price into the next close. The
realized figures move as follows:

| | Before | After |
|---|---|---|
| KRONOS-TRADE | −2.23% | −2.29% |
| SPY | −5.12% | −4.22% |
| Equal-weight | −4.34% | −4.29% |
| Shipped stream | −2.72% | −2.73% |

All four are through 2026-12-29. KRONOS-TRADE's lead over SPY shrinks from
+2.89 to +1.93 points.

*Not yet corrected* (each is a separate registered item):
- Dividends below the 0.5% re-anchor threshold are not booked. This
  understates KRONOS-TRADE, whose bond ETFs pay monthly, by about 0.8 points.
- Two re-anchor factors were distorted by the mid-session bars.

## KRONOS-VOLALPHA — the shipped overlay on a century of survivorship-free factors

*Registered as [DESIGN29](design/DESIGN29.md) before any file was fetched. The
holdout is 1926–2012 and is sealed until the Stage-2 code is hashed. This
entry records Stage 1. The verdict on KRONOS's overlay comes later, under the
rule registered in advance.*

**Data.**
- Ken French's daily and monthly factor files (built from the 202608 CRSP
  database).
- AQR's daily US BAB.
- Cboe's VIX.

All were fetched once on 2026-10-19 and pinned by SHA-256 in
`data/vendor/MANIFEST.json`. The raw files are archived locally and are not
redistributed.

**Stage 1: the published strategies replicate, so the program proceeds.** On
the current French vintage, all of the following land inside the tolerances
DESIGN29 fixed beforehand (`research/volalpha_replication.json`; gate X46):
- Moreira & Muir's Table 1;
- Cederburg et al.'s Tables 1 and 5;
- the look-ahead point of Liu, Tang & Zhou.

| Check | Published | KRONOS |
|---|---|---|
| MM spanning α, Mkt (SE) | 4.86 (1.56), β 0.61 | 4.93 (1.57), β 0.60 |
| MM spanning α, Mom | 12.51 (1.71), β 0.47 | 12.83 (1.72), β 0.45 |
| MM α, SMB / HML / RMW / CMA | −0.58 / 1.97 / 2.44 / 0.38 | −0.59 / 1.73 / 2.80 / 0.36 |
| COWY T1 Mkt Sharpe, original → managed | 0.42 → 0.51 | 0.42 → 0.52 |
| COWY T1 Mom Sharpe gain | +0.50 | +0.51 |
| COWY T5 Mkt real-time combination vs original | 0.42 vs 0.46 | 0.44 vs 0.46 (JK p 0.80) |
| COWY T5 Mom real-time combination vs original | 0.92 vs 0.49 | 0.93 vs 0.48 (p < 0.01) |
| Real-time-c managed Mkt, max drawdown | ~68–93% (LTZ abstract) | −90.8% (full-sample c: −54.4%) |

**What the replication says about the method.**

The market alpha needs the full-sample constant. With the constant estimated
in real time (1936-08 .. 2016-12), the spanning alpha falls to 3.40% (SE
2.30, t 1.5). Leverage then reaches 18.9×, and the −54% drawdown becomes −91%:
Liu, Tang & Zhou's point, reproduced.

The real-time investor who combines the managed and original factors gains
nothing on the market either: a Sharpe of 0.44 against 0.46.

Momentum is different. Its gain is large in real time as well.

KRONOS's overlay differs from the published rule:
- it is capped at 1.5×;
- it is braked;
- it forecasts volatility with a HAR model rather than last month's realized
  variance;
- it is smoothed and tilted.

Stage 2 asks whether that rule, unchanged from the shipped one, earns what
this one does not.

**Stage 2, the reveal: NO ALPHA SURVIVES.** The sealed code (digest
`7f11903f34b2d52f`, recorded in DESIGN29 amendment 2 before the run) was run
once (`research/volalpha.json`; gate X47). It ran the shipped overlay,
unchanged, on French's market from 1926:
- the HAR lever capped at 1.5×;
- the CVaR and drawdown brakes;
- the ±15% 21-day tilt.

That overlay improves the market's Sharpe ratio, but its alpha is spanned by
the factors.

| Market, shipped overlay | Holdout result |
|---|---|
| Sharpe, managed vs market (1927-07 .. 2012-12) | 0.53 vs 0.39; Ledoit-Wolf one-sided p 0.047 |
| Univariate spanning α (Newey-West t) | 2.67% (2.94), β 0.39 |
| Full-model α net of FF5 + UMD + BAB (1963-07 .. 2012-12) | **−1.19% (−1.18)**, R² 0.73 |
| Romano-Wolf adjusted p across the seven alphas | 0.86 |
| Univariate α by era | 1927–45 4.31 (t 1.97); 1946–62 1.59 (1.85); 1963–87 0.76 (0.64); 1988–2012 1.04 (0.79) |
| sup-Wald intercept break | 8.67 at 1998-04, p 0.051 |
| 2013-01 .. 2026-08 (contaminated, descriptive) | α −0.26% (t −0.2); Sharpe 0.73 vs 0.91 |

Two of the four registered criteria hold: the Sharpe gain, and positive alpha
in all four eras. Two fail: the full-model t ≥ 3 and Romano-Wolf survival.
The verdict is therefore NO ALPHA SURVIVES.

**Where the alpha goes.** The managed market loads on the defensive and trend
factors: RMW 0.10, UMD 0.10, BAB 0.06 and CMA 0.06. Once these are in the
model, nothing is left over. Most of the univariate alpha also comes from
before 1963. In each era since then it is about 1% a year and statistically
indistinguishable from zero.

The finding agrees with what the README already says on 2013–2026 data: the
overlay is risk control, not alpha. That claim now holds on a survivorship-free
century, net of the factors a referee would name.

**Costs do not decide it.** The overlay turns over 5.25 units of exposure a
year. At the univariate α, the breakeven one-way cost is 51 bp per unit of
turnover. Against the full-model α the breakeven is negative, so no cost is low
enough.

For comparison, the E-mini S&P 500 trades in ticks of 0.25 index points
($12.50 on a $50-per-point contract; CME Rulebook ch. 358). Half a tick is
0.125/L of notional, about 0.2 bp at an index level L near 6,000. Cost is
therefore not what is missing; the alpha is.

The IEX one-venue SPY spread is not measured. It needs the owner's acceptance
of IEX's data terms, and it could not change this verdict.

**Robustness.**
- **Bill-rate financing.** Financing leverage at DTB3 instead of French's RF
  (1954-02 on) leaves the full-model α at −1.23% (t −1.22).
- **The registered grid** (tilt × cap × brakes, 8 members, charged to the
  ledger):
  - Holdout Sharpes range from 0.457 to 0.530. The shipped member is the
    highest.
  - CSCV PBO across the grid is **0.80**: the in-sample winner lands below the
    out-of-sample median in 80% of splits. The ordering among tilt, cap and
    brake choices does not persist, so the shipped member's top rank is not
    evidence for those choices.
- **Selection risk.** The repo-wide PBO of 0.45 over 140 variants is restated
  here, per house rule.
- **DSR.** At N = 202 the DSR is 1.00, with SR0 taken from the grid's
  dispersion. That is uninformative here: it asks whether the managed market's
  Sharpe exceeds zero, and the market's own Sharpe does.
- **VIX.** The HAR lever's volatility forecast tracks VIX closely, with
  correlation 0.86 both in 1990–2012 and after.

**The family: the overlay does earn alpha on factor portfolios.** This is
reported under the registered Romano-Wolf correction, and it is not the
decision. Each factor was expressed in the shipped book's volatility units by
its trailing 10-year vol, then passed through the same overlay.

| Factor | Full-model α (t) | Romano-Wolf | Sharpe, managed vs raw (LW p) |
|---|---|---|---|
| SMB | 0.99 (1.14) | not rejected | 0.21 vs 0.15 (0.20) |
| HML | 5.78 (4.00) | rejected | 0.61 vs 0.43 (0.014) |
| RMW | 7.43 (4.66) | rejected | 0.75 vs 0.48 (0.015) |
| CMA | 4.80 (3.54) | rejected | 0.71 vs 0.60 (0.083) |
| UMD | 8.81 (3.97) | rejected | 0.88 vs 0.46 (< 0.001) |
| BAB | 12.18 (5.53) | rejected | 1.19 vs 0.81 (< 0.001) |

Hansen's SPA rejects "no managed factor has positive alpha" (p 0.0002). These
are real-time rules: no full-sample constant, every scale causal. The pattern
is the one the vol-management literature reports, momentum and BAB strongest.

**What the family result is not.** The alphas are in levered units: the median
vol scale runs from 1.6× to 3.3× before the overlay's own lever. They also
carry none of the factors' own trading costs. A long-short factor turns over
its stock legs every month and pays to short. The overlay adds its own
rescaling turnover on top. None of this can be priced from factor returns.

**What data would sharpen this, and why it stops here.**
- *Stock-level CRSP* would let the overlay run on a point-in-time version of
  the shipped 1/N book itself, rather than on the market proxy. It would also
  let the factor legs be rebuilt with their turnover, and costed.
- *TAQ* would supply consolidated effective spreads for those legs, and for
  SPY in place of a single venue. For the market overlay that cannot change
  the verdict: no cost is low enough to rescue an alpha of −1.19%. For the
  family it is the missing half of a net-of-cost claim.

Without either, no net-of-cost claim is made for the factor results. They
stand as gross, real-time spanning alphas.

**Trial ledger.** `design29_volalpha` charges 14 trials: the 8 grid members
and the 6 family factors. N goes from 188 to 202, and the shipped book's DSR
moves from 0.83 to 0.82. DESIGN28, if it runs, would take N to 225 rather than
the 211 it registered.

**Stage 4, the external checks: built, waiting on the owner.**
- *The broker paper account.* `run_paper.py` and
  `.github/workflows/paper.yml` trade the shipped overlay on SPY in a broker
  paper account. Once active, the workflow runs each weekday after the close
  and places whole-share market-on-open orders. It appends
  `live/paper_ledger.jsonl` with the broker's own `filled_at` timestamps.
  Until the owner adds the paper keys as repository secrets it is dormant and
  unscheduled. Through 2026-12-29 the nightly job reported success while
  doing nothing; a run without keys now exits 2 and fails. Gate X48 checks that:
  - the decision equals the shipped overlay's next-day exposure exactly, on
    every prefix tested;
  - the client refuses any host but the paper endpoint;
  - a dry run posts nothing;
  - fills are recorded once;
  - no credential reaches the ledger.

  Seven mutants were killed.
- *The S&P 500 Daily Risk Control index.* Its levels need a hand export,
  which only the owner can make.
- *The IEX one-venue spread.* It needs the owner's acceptance of the IEX
  Historical Data Terms of Use.
