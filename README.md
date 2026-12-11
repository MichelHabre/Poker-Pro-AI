# ♠️ Poker Pro AI

**An intelligent poker decision engine research project pursuing mathematics, game theory, and eventually machine learning.**

**[♠ Play the Live Demo](https://michelhabre.github.io/Poker-Pro-AI/)** · [Public deployment verification](docs/deployment-v0.3.1.md)

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Version](https://img.shields.io/badge/Version-0.4.0a1-blue)
![Status](https://img.shields.io/badge/Status-In%20Development-orange)
![Field](https://img.shields.io/badge/Field-Artificial%20Intelligence-purple)
![Tests](https://img.shields.io/badge/Validation-See%20Report-brightgreen)

---

## V0.3F visual playground — v0.3.1

Play simulated heads-up hands, watch bounded scripted demonstrations, inspect
selected engine outputs and replay actual audited hands in the browser. The same
Python **0.3.1** engine runs in a dedicated Pyodide worker with PokerKit0.7.8;
TypeScript only presents authoritative values. No strategic AI is implemented.

**Local preview:** http://127.0.0.1:4173/Poker-Pro-AI/ after following the
[local build instructions](docs/playground-local-and-deployment.md).
**V0.3F is completed, released, owner-deployed and publicly verified** at the Live
Demo above, from immutable release commit `2f9666ff275d7cff287f6225bcf5828371b45941`.
[Verification and limitations](docs/deployment-v0.3.1.md) distinguish independent
public tests from owner observations. Further deployment changes require separate approval. V0.4A has separate final publication approval below; subsequent research and
deployment changes remain gated.
See [release notes and validation](docs/release-notes-v0.3.1.md).

![Actual public desktop playground](docs/screenshots/v0.3.1-public-desktop.png)

[Public mobile](docs/screenshots/v0.3.1-public-mobile.png) ·
[Public settlement](docs/screenshots/v0.3.1-public-settlement.png) ·
[Original local desktop](docs/screenshots/v0.3f-desktop.png) ·
[Review desktop](docs/screenshots/v0.3f-review-desktop.png) ·
[Review mobile](docs/screenshots/v0.3f-review-mobile.png) ·
[Discarded state](docs/screenshots/v0.3f-review-unavailable.png) ·
[Original mobile](docs/screenshots/v0.3f-mobile.png) ·
[Validation](docs/validation-v0.3f.md) ·
[Final-review corrections](docs/review-corrections-v0.3f.md) ·
[Browser measurements](docs/browser-performance-v0.3f.md) ·
[Information boundaries](docs/playground-information-boundaries.md) ·
[Protocol1](docs/playground-protocol-v1.md)

Local validation: **908 normal tests** (all838 original tests retained), exhaustive
2,598,960 hands/7,462 values, strict typing32 production modules/22 scripts,
**51 actual browser tests** across Chromium/Firefox/WebKit, each comparing106
native response/action/replay boundaries. Browser Python3.12.7; native compatibility
3.11–3.13 is independently checked by CI. Desktop/tablet/mobile viewports are tested;
physical iOS/Android devices are not certified. See report for final-head CI.

The preserved pre-review build measured local loopback startup spans1.37–7.44s,
bounded checkdown hand31–198ms,
100-sample mathematical workload68–459ms, committed WASM heap34.625MiB.
Workload, cache, transfer/memory caveats and original/final raw data are in the
browser report. These are neither strategic decision latency nor production
internet/mobile guarantees.

## V0.4A game-theoretic foundation — v0.4.0-alpha.1 prerelease

Typed finite two-player zero-sum game contracts, exact rational chance/utility values,
bounded history traversal, and a separate research-layer Kuhn poker model are
implemented and independently reviewed in PR #24. Independent complete-tree validation compares
**55 histories, 54 edges, 30 terminal payoffs and 12 information sets**, including
perfect recall across all 24 player histories. Generic contracts remain independent
of NLHE, the optional evaluator and the browser. V0.4A itself contains no strategy evaluator.

Validation: **1,025 normal tests**, retained exhaustive2,598,960-hand/
7,462-value ranking, strict typing, source/wheel checks and all51 browser tests pass.
See [specification / accepted ADR0010](docs/decisions/0010-finite-game-foundation.md),
[validation and raw evidence](docs/validation-v0.4a.md) and
[remaining roadmap](docs/roadmap.md). V0.4A has final technical and publication
approval for [v0.4.0-alpha.1](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.4.0-alpha.1),
Python **0.4.0a1**, following history-preserving implementation and release-alignment
PRs. [Release validation](docs/release-validation-v0.4a.md) and the release record
retain final-main/tag CI and publication evidence. **v0.3.1 remains the latest regular
release and the unchanged deployed application.** Further deployment requires separate approval. Existing LIMITED / NOT EVALUATED readiness assessments remain.

## V0.4B exact strategy evaluation — candidate, not released

Immutable complete behavioral profiles, exact player/chance reach and expected
utility, information-set-consistent best response, unilateral gains, NashConv and
half-sum exploitability are implemented for bounded two-player zero-sum games.
Independent Kuhn ledger enumeration checks **640 pure-policy values**, ten maxima
and ten returned policies across three supplied equilibria, uniform and asymmetric
fixtures. These evaluate supplied toy-game strategies; no strategy is trained and
no NLHE strategic capability or convergence is established.

**1,094 normal tests** pass locally, retaining all1,025 baseline tests and exhaustive
2,598,960-hand/7,462-value validation. Source/rebuilt-wheel checks pass in both
optional evaluator modes. [Validation and measured workloads](docs/validation-v0.4b.md)
include environment, raw timings, resource limits and extrapolation caveats.
Package remains **0.4.0a1**; alpha.2/Python0.4.0a2 is proposed only. Candidate branch
and PR are for independent review; merge, release preparation/tag/publication,
deployment, V0.4C, CFR and training remain separately gated. Cost **$0 CAD**.

## Overview

Poker Pro AI (PP) is an independent artificial intelligence research and engineering project focused on developing a professional-level No-Limit Texas Hold'em decision engine.

Poker Pro AI aims to combine mathematical reasoning, game-theoretic optimization, probabilistic modeling, self-play, and machine learning to make informed decisions in environments characterized by incomplete information and uncertainty.

The project's long-term ambition is to develop a strategically competitive, computationally efficient, and explainable poker intelligence system. These are research objectives, not demonstrated capabilities.

**V0.3.0 — Poker Simulation Engine is the approved consolidated regular release,
Python package 0.3.0.** It integrates V0.2 mathematics and the five preserved V0.3
prereleases. This remains pre-1.0 research, not production certification or completed
AI. [Official release](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.3.0)
records final release-preparation PR/commit and verified main/tag CI.
No trained strategy, professional strategic performance or GTO convergence is established.

**V0.2B is released as the v0.2.0-alpha.2 prerelease, adding exact probability, static weighted ranges and exact/Monte Carlo showdown equity to V0.2A cards, deterministic decks and five/seven-card hand evaluation. V0.2C completes the initial mathematical foundation as the v0.2.0-alpha.3 prerelease, adding assumption-dependent EV and decision mathematics. Those mathematical prereleases contain no executable betting. V0.3B below adds per-street betting; the released mathematical milestones contain no full simulator. V0.3D below adds bounded complete heads-up execution; no strategy, trained model or API service is implemented. The V0.3F release above adds an isolated browser interface.**

> The objective is to evaluate decisions with incomplete information, rather than predict the winning cards. Optimality must be established for a specified game and method; it is not assumed.

## V0.3.0 completed — consolidated poker simulation engine

All five V0.3 submilestones and V0.2 mathematics are integrated without production
changes, new dependencies or rule/schema changes during consolidation/publication.
**838 normal tests** (822 retained+16 cross-module cases), exhaustive **2,598,960
hands /7,462 ordered values**, typing **30 production modules /22 scripts**, Python
**3.11–3.13**, both clean installed-wheel modes and source-archive rebuild validation.
New tests connect selected observations/information, explicitly privileged scenario
equity/terminal EV, matched-pot refunds, actual settlement and both replay contracts.

Consolidation reran1,000 states/100 completed sampled hands; historical10,000-node/
1,000-hand evidence remains separately preserved, not rerun. M4 Max/CPython3.12.16
trusted measurements: checkdown **2.430ms**, raise-after90 **2.588ms**, sustained
**394.90hands/s**. Small differences are not new algorithmic improvements. Historical
V0.3E initialization regression3.50% remains documented. No training throughput,
professional strategy or full strategic decision latency claim.

[Release summary](docs/release-notes-v0.3.0.md), [original consolidated validation](docs/validation-v0.3.0.md),
[critical review](docs/review-v0.3.0.md) and [publication checklist](docs/release-v0.3.0-checklist.md).
The official release record supplies post-commit CI/publication evidence. Package
**0.3.0**; earlier prereleases/measurements retain their original metadata.

The subsequent **V0.3F v0.3.1 release** is described above. Its pinned browser
stack is validated and the public deployment is independently verified; further
deployment changes require separate owner authorization. No interface was added during the historical V0.3.0 publication.

## V0.3E completed — simulator efficiency and readiness assessment

The alpha.5 prerelease adds engine-owned immutable execution handles that inherit
verified full-hand provenance while reusing existing lifecycle/rule code and retaining
all betting, physical-card and settlement checks. The fully audited HandEngine remains
the reference and untrusted-state boundary. A final-state-only actual replay path
preserves complete evidence verification; existing full-state replay remains available.
An exact observation-based information key excludes operational IDs and hidden data.

Measured M4 Max/CPython3.12.16 workloads: checkdown with observations **14.010 →
2.443 ms** (5.73×); raise after90 actions **122.713 →2.620 ms** (46.83×);
sustained fixed-schedule simulation **69.39 →393.53 complete hands/s** (5.67×).
Initialization regressed3.50%; no blanket speedup, training throughput or full strategic
decision latency is claimed. Validation: **822 normal tests**, retained exhaustive **2,598,960 hands /7,462
ordered values**, strict typing **30 production modules /22 scripts**.
Independent validation visited **10,000 bounded tree nodes**
and completed **1,000 randomized hands**, supplementing retained mathematical references.

See [validation/performance/resource evidence](docs/validation-v0.3e.md),
[ADR0008](docs/decisions/0008-trusted-execution.md),
[information-set contract](docs/information-set-v1.md) and
[readiness matrix](docs/training-readiness-v0.3e.md). Bounded NLHE research remains
**LIMITED**; large-scale solving/training is unestablished. V0.3E is completed as **v0.3.0-alpha.5**, Python **0.3.0a5**.
[Release notes](docs/release-notes-v0.3e.md) and the
[official prerelease](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.3.0-alpha.5)
retain publication and CI evidence.
No strategy, training, multiway betting, interface/API or deployment was implemented.

## V0.3D completed — complete heads-up execution and deterministic replay

The alpha.4 prerelease composes the validated betting and settlement engines into a
complete immutable **heads-up** hand lifecycle: explicit/private-seeded initialization,
automatic burns and streets, all-in runouts, complete refund provenance and automatic
terminal settlement. Caller-owned hand IDs and public-path request bindings distinguish
hands and sibling branches. Selected public/player views and fixed error enums isolate
privileged state and exception chains. Bounded versioned JSON replay recomputes events
from the explicit initial deck and accepted commands; recorded evidence is verified.

Validation: **720 normal tests**, retained exhaustive 2,598,960-hand/7,462-value
validation, strict typing and both installed-wheel modes. See
[ADR 0007](docs/decisions/0007-full-hand-replay.md), [lifecycle](docs/lifecycle-v1.md),
[replay format](docs/replay-format-v1.md) and [validation/measurements](docs/validation-v0.3d.md).
Python package **0.3.0a4**; [release notes](docs/release-notes-v0.3d.md) and the
[official alpha.4 prerelease](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.3.0-alpha.4)
record publication and CI evidence.
This is bounded research simulation, with history-dependent audit costs; no multiway
betting, strategy, external bankroll service or training-readiness claim. V0.3E above is separately completed.

## V0.3C — completed pot construction and settlement

The alpha.3 prerelease adds **integer-chip settlement**, separate from pre-settlement
snapshots: 2–9-player contribution layers, eligibility, unmatched refunds, per-pot
winner determination through HandEvaluator, split pots and distinct clockwise
odd-chip recipients. Executable betting integration remains **heads-up only** and
accepts terminal-awaiting-settlement states. Final ledgers hold absolute balances;
old refunds are not credited again. Showdown exposes winning hands plus legitimate
prior exposures, not all private hands. Fold settlement needs no evaluation.

Validation: **619 normal tests** plus retained exhaustive five-card/7,462-value
validation; independent unit-height reference, bounded cases, seeded properties and
installed-wheel smoke. See [ADR 0006](docs/decisions/0006-settlement-accounting.md)
and [V0.3C validation and measurements](docs/validation-v0.3c.md). Package version is
**0.3.0a3**; [alpha.3 release notes](docs/release-notes-v0.3c.md) and the
[official prerelease](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.3.0-alpha.3)
record publication evidence. That alpha.3 release has no automatic streets or full replay;
V0.3D above now adds them. No multiway betting, trained strategy or training-readiness claim.

## V0.3B — completed heads-up betting mechanics

The alpha.2 prerelease implements a **PP-owned heads-up, per-street betting engine**:
explicit-deck initialization, compact legal-action bounds, atomic immutable
transitions, per-player reopening, response obligations and explicit unmatched
refunds. Schema-2 betting state composes unchanged schema-1 snapshots; observations
remain selected public values plus own cards. Runtime accepts **exactly two seats**.
That released alpha.2 engine has no payouts, automatic streets or full replay serialization; V0.3C above adds settlement separately.

The bounded final provider investigation supports the authorized independent
fallback; PokerKit stays approved for evaluation/research comparison only. PP rules
remain `nlhe-cash-v1`. Multiple odd-chip settlement was deferred to V0.3C and is now implemented in the completed settlement section above. See [ADR 0005](docs/decisions/0005-betting-engine.md) and
[V0.3B validation](docs/validation-v0.3b.md) for independent fixtures, 529 normal
tests, bounded search, benchmark measurements and remaining gates.

Historical V0.3B package version is **0.3.0a2**, GitHub prerelease **v0.3.0-alpha.2**.
[Release notes](docs/release-notes-v0.3b.md) and the
[official prerelease](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.3.0-alpha.2)
record publication evidence. V0.3C settlement is completed in alpha.3.
No strategic action selection, trained intelligence or full decision latency claim.

## V0.3A — completed contracts and simulator feasibility

The [v0.3.0-alpha.1 prerelease](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.3.0-alpha.1) adds immutable library-neutral configuration, player/table/action
and omniscient-state contracts, plus a validated observation projection. Core stays
standard-library-only. That V0.3A release contains no executable betting or settlement;
V0.3B above adds per-street betting only, not a complete simulator. Configurations support 2–9 occupied seats;
that is structural support, **not multiway simulation**. The historical V0.3A package version is **0.3.0a1**, with 449 normal tests. The earlier 305-test mathematical baseline is retained.

[Rules v1](docs/game-rules-v1.md), [feasibility ADR](docs/decisions/0004-simulator-feasibility.md)
and [V0.3A validation](docs/validation-v0.3a.md) describe 449 normal tests, retained
exhaustive validation and measured contract/prototype workloads. Observations contain
selected immutable public values and the player's own cards; hidden opponents,
burns, deck order and RNG metadata cannot flow through the projected object.

PokerKit remains adopted **only for hand evaluation**. Research fixtures support a
future gated adapter trial but expose short-big-blind and multiple-odd-chip
convention mismatches, global-RNG initialization and mutable-state concerns.
No complete simulator adoption, training throughput or full decision latency is
established. Owner review approves the gated hybrid for **further investigation
only**, with all production adoption gates retained. V0.3B subsequently approved PP-owned heads-up betting in ADR 0005; the complete PokerKit simulator remains unapproved.
[Release notes](docs/release-notes-v0.3a.md) retain the implementation/release PRs,
final commit, CI, performance limitations and outstanding adoption decisions.

## Project Objectives

Long-term objectives, subject to validation, resource constraints, and milestone approval:

- Develop a mathematically rigorous poker decision engine.
- Evaluate decisions through expected value and probabilistic analysis.
- Approximate Game Theory Optimal (GTO) strategies where the game and method support that objective.
- Learn and improve through reproducible self-play, beginning with bounded experiments.
- Investigate opponent behavior and strategic tendencies.
- Pursue low-latency decision inference, with measured performance.
- Support multiple independent input and output interfaces.
- Benchmark performance against established poker strategies and AI systems where reproducible comparisons are feasible.

Large-scale self-play and machine learning remain later research possibilities; neither is authorized or underway.

## System Architecture

Poker Pro AI follows a modular architecture that separates strategic intelligence from data acquisition, training infrastructure, and user interfaces. The mathematical and heads-up simulator packages are implemented; application/training layers remain placeholders. V0.2A implements card/deck primitives and a hand-evaluation adapter; V0.2B adds library-neutral probability, static ranges and showdown equity. V0.2C adds discrete EV, explicit terminal models and precomputed equity valuation. V0.3A–E add authoritative heads-up simulation, settlement, replay and exact information preparation. Strategic and application components remain future work.

The following diagram is a **conceptual future data flow**, not a diagram of implemented capabilities or Python import dependencies. Opponent modeling and trained strategies are later research options.

```mermaid
flowchart TD
    A[Input Adapters] --> B[Game State Validation]
    B --> C[Poker Pro AI Engine]
    C --> D[Mathematical Analysis]
    C --> E[Game Theory]
    C --> F[Opponent Modeling]
    C --> G[Trained Strategy]
    D --> H[Decision Optimization]
    E --> H
    F --> H
    G --> H
    H --> I[Decision API]
    I --> J[Authorized Interactive Training Interface]
    I --> K[Offline Hand Analyzer]
    I --> L[Future Interfaces]
    M[Training and Self-Play] --> G
```

The core must remain independent of interfaces, external language models, training infrastructure, and third-party poker-library types. Python import dependencies follow these boundaries:

| Package | May import project layers | Responsibility |
|---|---|---|
| `core` | None | Domain values, mathematics, decision and simulator contracts |
| `adapters` | `core` | External inputs and simulation-library translation |
| `training` | `core`, `adapters` | Reproducible experiments and self-play orchestration |
| `api` | `core`, `adapters` | Application orchestration and serialization |
| `interfaces` | `api` | Presentation clients |

The core is standard-library-only. See the existing [architecture specification](docs/architecture.md) and [permanent engineering instructions](AGENTS.md).

## Core Intelligence

Long-term capabilities; V0.2A implements cards/decks/high-hand evaluation; V0.2B adds mathematical probabilities and showdown equity. Strategic systems remain future work. Training and input/output components sit outside the core.

| Component | Intended purpose |
|---|---|
| Mathematical Engine | Equity, probability, combinatorics and expected value |
| Game Theory Engine | Equilibrium approximation and strategy optimization |
| Range Analysis | Probabilistic modeling of opponent hands |
| Opponent Modeling | Investigation of behavioral and strategic patterns |
| Training Infrastructure | Self-play and potentially reinforcement learning |
| Decision Engine | Action evaluation and bet-size optimization |
| Input Adapters | Standardized game-state acquisition |
| API | Communication between the engine and external interfaces |

## Research Foundations

Candidate research references for future study include:

- [Cepheus](https://poker.cs.ualberta.ca/cfr_plus.html) — CFR+ applied to heads-up **limit** Texas Hold'em.
- [DeepStack](https://arxiv.org/abs/1701.01724) — Continual re-solving and neural value estimation for heads-up no-limit poker.
- [Libratus](https://ijcai.org/proceedings/2017/772) — Strategic abstraction and nested subgame solving.
- [Pluribus](https://doi.org/10.1126/science.aay2400) — Research on superhuman six-player no-limit poker AI.
- [ReBeL](https://arxiv.org/abs/2007.13544) — Reinforcement learning combined with search in imperfect-information games.
- [Student of Games](https://arxiv.org/abs/2112.03178) — Guided search, self-play learning, and game-theoretic reasoning across perfect- and imperfect-information games.

These references do not establish PP's performance or imply that their guarantees transfer to multiway NLHE. They have not been reproduced by this project.

Key research areas include:

- Counterfactual Regret Minimization (CFR)
- Monte Carlo simulations
- Nash equilibrium approximation
- Bayesian inference
- Reinforcement learning
- Neural policy and value estimation
- Imperfect-information games
- Decision-making under uncertainty

The [research directory](research/README.md) organizes paper notes, dataset provenance, and algorithm specifications. No external dataset or paper collection has been downloaded.

## Technology Stack

| Technology | Role | Status |
|---|---|---|
| Python | Core development | Requires 3.11+; consolidation locally validated on 3.11/3.12/3.13 |
| pytest | Automated testing | 908 passing normal tests (838 retained + 70 playground cases), plus one exhaustive test |
| mypy | Static type checking | Active; strict checks on core and adapter modules |
| GitHub Actions | Continuous integration | Python 3.11/3.12/3.13 plus actual Chromium/Firefox/WebKit; exhaustive on 3.12; final-main/tag evidence in release notes |
| PokerKit | Optional hand evaluation and research | Optional 0.7.8 hand evaluator behind an adapter; complete PokerKit simulator not adopted; PP owns simulation |
| NumPy | Numerical computing | Future candidate; not selected or installed as a project dependency |
| OpenSpiel | Game-theoretic algorithms | Future candidate; not selected or installed as a project dependency |
| PyTorch | Machine learning | Future candidate; not selected or installed as a project dependency |
| FastAPI | Engine API | Future candidate; not selected or installed as a project dependency |
| Next.js | User interfaces | Not selected; static TypeScript playground implemented, public deployment owner-gated |

Mandatory runtime dependencies remain empty; the optional `evaluation` extra pins PokerKit 0.7.8, also included in development requirements. Prefer validated existing functionality over rebuilding it; PokerKit adoption is subject to the [existing evaluation and adoption gate](docs/decisions/0001-pokerkit.md). Avoid paid services and unnecessary dependencies.

## Development Roadmap

This summary follows the existing [development roadmap](docs/roadmap.md), which contains exit criteria and open decisions. V0.1 and all three initial mathematical submilestones V0.2A, V0.2B and V0.2C are completed, with separate prereleases preserved. Consolidated v0.2.0 received final technical/publication approval. V0.3A–V0.3E are completed; V0.3.0 consolidation is released; V0.3F is completed, released, deployed and publicly verified as v0.3.1; V0.4A is completed with alpha.1 publication approval; V0.4B is an authorized implementation candidate pending independent review.

- [x] **V0.1 — Architectural Foundation**
  - Repository initialization and modular project structure
  - Development standards, testing infrastructure, and static typing
  - Research organization and preliminary PokerKit evaluation
- [x] **V0.2A — Cards, Decks and Hand Evaluation (v0.2.0-alpha.1 prerelease)**
  - Standard 52-card representation, parsing, deck operations and 1,326/169 starting-hand partition
  - Library-neutral five/seven-card evaluation through PokerKit
  - Exhaustive five-card validation, independent seven-card checks, and measured benchmarks
- [x] **V0.2B — Probability and Equity (v0.2.0-alpha.2 prerelease)**
  - Exact combinatorics, hypergeometric/physical draw-completion events
  - Exact and reproducible Monte Carlo common-pot equity, including multiway ties
  - Static weighted ranges, correct joint conditioning, budgets, uncertainty and measured calibration
- [x] **V0.2C — Expected Value and Decision Mathematics (v0.2.0-alpha.3 prerelease)**
  - Exact discrete net EV, variance, pot odds and explicit terminal call/bet/check models
  - Pairwise stack metrics, sensitivity, indifference boundaries and affine equity uncertainty
  - Independent cashflow references, validation and measured mathematical workloads
- [x] **V0.2.0 — Mathematical Foundation (regular pre-1.0 release)**
  - Complete regression, cross-module integration review and isolated distribution validation
  - Consolidated documentation and regular-release notes; no new mathematics
- [x] **V0.3A — Game-State Architecture and Simulator Feasibility (v0.3.0-alpha.1 prerelease)**
  - Immutable configuration/state/actions, formal rules and isolated observations
  - Bounded PokerKit fixtures, measured prototypes and proposed adoption gates
- [x] **V0.3B — Betting Mechanics (v0.3.0-alpha.2 prerelease)**
- [x] **V0.3C — Pot Construction and Payouts (v0.3.0-alpha.3 prerelease)**
- [x] **V0.3D — Complete Simulation and Deterministic Replay (v0.3.0-alpha.4 prerelease)**
- [x] **V0.3E — Simulator Optimization, Independent Validation and Training Readiness (v0.3.0-alpha.5 prerelease)**
- [x] **V0.3.0 — Poker Simulation Engine (approved regular release)**
- [x] **V0.3F — Visual Simulator Playground (v0.3.1; released, deployed, publicly verified)**
- [x] **V0.4A — Game-Theoretic Foundation (v0.4.0-alpha.1 prerelease)**
  - Typed finite-game contracts, exact Kuhn and independent full-tree/recall checks
- [ ] **Remaining V0.4 — Game Theory Research (separately gated)**
  - CFR on a small, formally specified imperfect-information game
  - Written regret equations and information sets
  - Independently checked game values and convergence diagnostics
- [ ] **V0.5 — Bounded NLHE and Self-Play**
  - Documented abstractions and local self-play experiments
  - Resource limits and held-out evaluation
  - Explicit abstraction error; no claim of full-game equilibrium
- [ ] **V0.6 — Offline Analysis API and Authorized Training Client**
  - Versioned serialization and standardized input/output
  - Integration tests and independent interface communication
  - Offline hand analysis and authorization constraints
- [ ] **Later Research — Scalable Solving and Potential Machine Learning**
  - Separate approval, dataset rights, and zero-budget compute feasibility
  - Reproducible baselines before considering neural models or larger training runs
  - Opponent modeling, advanced interfaces, and performance optimization subject to further design

V0.7–V1.0 milestones and release criteria have not been defined in the existing roadmap. A professional-level release remains a long-term objective without a promised date or strength level.

All three initial mathematical submilestones are complete: V0.2A cards/decks/evaluation, V0.2B probability/equity, and V0.2C expected value/decision mathematics. Their prereleases remain separate historical records. The [consolidation checklist](docs/release-v0.2.0-checklist.md) records regression, documentation, integration and compatibility review, approval and publication evidence. V0.3A and V0.3B are completed; V0.3C is completed; V0.3D and V0.3E are completed; consolidation is released; V0.3F is completed, released, deployed and publicly verified as v0.3.1. Further deployment changes and V0.4B merge/publication require separate approval.

## Performance and Validation

Poker Pro AI prioritizes measurable performance over unverified claims. No strategic performance results are available. [V0.2B validation](docs/validation-v0.2b.md) records exact equity, sampling calibration and local performance: about 0.210 s for 990 unknown-opponent river outcomes; 100,000 Monte Carlo samples took about 21 s heads-up and 32 s multiway on the measured M4 Max workload. These are single local warm measurements, not inference guarantees. A separate profile spent approximately **95%** of engine time in hand evaluation. **Full decision latency has not been established.** V0.2A evaluator microbenchmarks and correctness evidence are in the [validation report](docs/validation-v0.2a.md).

Candidate evaluation measures include:

- Expected value loss against an explicit reference
- Win rate in controlled simulations (bb/100), with uncertainty estimates
- Strategy exploitability where computable and appropriate to the game
- Equity calculation accuracy against exact references
- Legal-action correctness and chip conservation
- Inference latency on specified hardware and workloads
- Generalization to held-out scenarios

All critical mathematical and strategic components must undergo automated testing and independent validation before integration. Training and benchmarks must record configuration, seeds, source revision, dependency versions, sample counts, and uncertainty. Seeds alone do not guarantee cross-version replay or statistical validity.

## Engineering Principles

**Accuracy.** Mathematical correctness is the foundation of strategic intelligence.

**Performance.** Use measured workloads to guide efficient algorithms and inference optimization.

**Modularity.** The engine must remain independent of its interfaces.

**Explainability.** Decisions should be supported by measurable strategic and mathematical reasoning.

**Reproducibility.** Training results and benchmarks must be independently verifiable.

**Scalability.** The architecture should accommodate progressively more sophisticated models and training methods as evidence and resources permit.

## Local Development

Use a free Python 3.11+ interpreter and a virtual environment on macOS. The system Python may be too old. No paid service, account, or API key is required.

```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pip install --no-build-isolation --no-deps -e .
python -m pytest
python -m pytest -m slow -s  # all 2,598,960 five-card hands
python -m mypy
python -m mypy scripts/*.py
python -m pip check
# Optional local research measurements (bounded, may take several minutes):
python scripts/benchmark_equity.py --counts 1000,10000,100000
python scripts/calibrate_equity.py
python scripts/benchmark_decision_math.py
```

Use `python3.12` instead if that is your installed supported interpreter. First installation requires network access. [pyproject.toml](pyproject.toml) is the package metadata authority; [requirements-dev.txt](requirements-dev.txt) pins the development environment, including transitive dependencies. Keep direct development pins aligned when updating. These pins are not a hash-verified supply-chain lock.

For core-only installation use `python -m pip install .` in a clean environment. The core requires no third-party runtime dependency. To use the PokerKit adapter install `python -m pip install '.[evaluation]'` (PokerKit 0.7.8). A local wheel can be built without publication using `python -m pip wheel --no-build-isolation --no-deps --wheel-dir /tmp/pp-dist .` after installing development requirements. The [distribution smoke script](scripts/smoke_distribution.py) checks an installed wheel with an isolated interpreter; it is also exercised in CI. The source archive manifest preserves tests/references, reports, scripts and notices. No PyPI publication is requested.

Existing documentation remains available:

- [Architecture](docs/architecture.md)
- [Development roadmap](docs/roadmap.md)
- [PokerKit decision record](docs/decisions/0001-pokerkit.md)
- [V0.1 validation record](docs/validation.md)
- [V0.2A validation, usage and benchmarks](docs/validation-v0.2a.md)
- [Permanent engineering instructions](AGENTS.md)
- [GitHub milestone workflow](docs/github-workflow.md)
- [Changelog](CHANGELOG.md)
- [V0.2A critical review](docs/review-v0.2a.md)
- [V0.2B validation, formulas and benchmarks](docs/validation-v0.2b.md)
- [Equity architecture and sampling model](docs/decisions/0002-showdown-equity.md)
- [Future optimization candidates (record only)](docs/future-optimizations.md)
- [V0.2C validation, references and benchmarks](docs/validation-v0.2c.md)
- [Decision mathematics and assumptions](docs/decisions/0003-decision-mathematics.md)
- [Consolidated v0.2.0 publication checklist](docs/release-v0.2.0-checklist.md)
- [Consolidated validation and integration review](docs/validation-v0.2.0.md)
- [V0.2.0 regular-release notes](docs/release-notes-v0.2.0.md)
- [Research workspace](research/README.md)

## Current Development Status

Current published prerelease: **v0.4.0-alpha.1**, Python **0.4.0a1**.
V0.4B adds a candidate exact strategy-evaluation layer with **1,094 normal tests**;
it is not merged or released. See its validation report above.
Latest regular/deployed release remains **v0.3.1**, Python **0.3.1** (908 tests at release).
The current suite retains
exhaustive **2,598,960 five-card hands /7,462 ordered comparison values**,
strict typing for **41 production/research modules /25 scripts** and the build helper, Python **3.11–3.13** CI,
both installed-wheel modes and unchanged durable cross-runtime replay fixtures.
PP owns authoritative heads-up simulation and general2–9-player settlement math;
PokerKit stays optional evaluation/research infrastructure. Trusted execution reduces
redundant reconstruction while retaining the audited reference and all existing
betting/physical/chip/settlement checks. Actual final-only and all-state replay have
distinct output-retention contracts with compatible evidence semantics.

Readiness remains **LIMITED** for small-game preparation and bounded heads-up NLHE,
**NOT EVALUATED / NOT READY** for large-scale solving/neural training. No strategic
strength, trained intelligence, unrestricted concurrency or full strategic decision
latency is established. See [consolidated validation](docs/validation-v0.3.0.md),
[readiness matrix](docs/training-readiness-v0.3e.md),
[release notes](docs/release-notes-v0.3.0.md) and
[consolidation validation/publication checklist](docs/release-v0.3.0-checklist.md).

Historical M4 Max/CPython 3.12.16 settlement benchmarks include normal validation:
heads-up/nine-level pot construction **6.727/58.297 µs**, actual heads-up/nine-player
showdown accounting **213.095/1,081.549 µs**, terminal-fold integration **123.491 µs**.
Retaining 100 results traced **92,416 bytes** incremental Python allocations, not RSS
or training memory. Historical approximately 95% evaluator bottleneck and O(history)
betting audits remain; full decision latency and training readiness are unestablished.

The historical consolidated **v0.2.0 regular release** contains **305 normal tests plus the exhaustive test**, package metadata 0.2.0, independent integration regressions and clean-wheel validation. Production source is byte-identical to alpha.3; no public mathematical contract, dependency pin or algorithm changed. Approved [PR #7](https://github.com/MichelHabre/Poker-Pro-AI/pull/7) merged as `d51f4d2`, preserving all four consolidation commits. The [official release record](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.2.0) supplies final documentation PR, validated release commit and main/tag CI evidence. This remains pre-1.0 research; no strategic strength or trained policy is claimed.


The latest historical mathematical prerelease is [**v0.2.0-alpha.3 — Expected Value & Decision Mathematics**](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.2.0-alpha.3), Python package version **0.2.0a3**. [PR #5](https://github.com/MichelHabre/Poker-Pro-AI/pull/5) merged as `d149754`, preserving all five implementation commits. Release preparation uses a separate validated PR; final-main and tag CI evidence is linked in the release notes. Earlier v0.1.0, v0.2.0-alpha.1 and v0.2.0-alpha.2 tags remain unchanged.

- V0.2B release evidence: **168 normal tests** plus one slow test. Python 3.11/3.12/3.13 compatibility is covered locally and in remote CI; strict typing and dependency checks pass.
- Retained exhaustive validation covers all **2,598,960** five-card hands, exact category counts, all **7,462** comparison values and their complete ordering. Independent sampled seven-card checks include 10,000 hands and 10,000 suit relabelings; they are not exhaustive seven-card validation.
- Exact combinatorics, hypergeometric probabilities and board runouts; static weighted ranges; joint conditioning on legal disjoint holdings; exact and Monte Carlo showdown equity with fractional multiway ties, explicit budgets and sampling uncertainty. Draw completion and showdown equity are distinct from strategic action value.
- Independent test-only equity enumeration and analytic fixtures validate common-pot shares, including all 990 known-opponent flop runouts (908/990 hero equity), joint-range collision conditioning and multiway ties.
- Calibration used preselected seeds 0–19 at 100/1,000/10,000 samples. Observed RMSE was 0.03516430/0.00916348/0.00313254; approximate normal 95% interval coverage was 18/20,20/20,20/20 and Hoeffding coverage 20/20 at each size. This is descriptive evidence, not a calibration guarantee or a measure of range-model error.
- V0.2C is completed: **297 normal tests plus one exhaustive test**, strict production/script typing, independent cashflow and affine uncertainty checks; Python 3.11–3.13 compatibility. Sampling uncertainty and source provenance remain explicit.
- Those historical mathematical prereleases include no strategic policy, betting simulator, website, API or training run. Current heads-up simulation is described above; professional strategic strength, GTO convergence and trained intelligence remain unestablished. Total paid-service expenditure: **$0**.

Measured V0.2B workload environment: macOS 15.7.3 arm64, CPython 3.12.16, PokerKit 0.7.8, Apple M4 Max (Mac16,6), 36 GiB RAM, seed 20261207. Warmup was 100 samples followed by one timed batch at each size; scenarios were preconstructed and engine preparation was included. At 100,000 accepted samples, heads-up unknown-river equity took **20.973482 s**, multiway known-turn **31.519730 s**, weighted river **21.296187 s**, and overlapping ranges **31.796916 s**. These are single workload measurements, not per-request latency percentiles or training throughput. Separate small-workload cold requests took 0.140–0.456 s; traced Python allocation peaks were about 7–551 kB, not RSS or unrestricted-request memory limits.

Approximately **95%** of cumulative engine time in a separate 1,000-sample profile was spent in evaluation. **Full decision latency has not been established.** [Future optimization candidates](docs/future-optimizations.md) record seven-card evaluation, rejection sampling, exact-enumeration scaling and memory budgeting without changing the validated implementation. Exact count budgets do not bound bytes or wall time; rejection can exhaust its attempt cap. Static range assumptions, one common pot, no rake/side pots and unmeasured range-model error remain limitations.

See the preserved [V0.2B validation/review report](docs/validation-v0.2b.md), [raw workload data](docs/benchmarks/v0.2b-macos-python312.json), [calibration observations](docs/benchmarks/v0.2b-calibration-python312.json), and historical [V0.2A report](docs/validation-v0.2a.md). PokerKit 0.7.8 remains an optional hand-evaluation adapter behind the library-neutral port; the core has no mandatory third-party dependency. Evaluator correctness and equity accuracy do not establish strategic strength.

V0.2C [mathematical workloads](docs/validation-v0.2c.md) use exact rational expectations relative to the current decision (committed chips are sunk), explicit terminal assumptions and supplied behavior probabilities. On the documented M4 Max/CPython 3.12.16 environment, median batch means were **2.48 µs** for terminal call EV, **7.18 µs** for hypothetical bet EV, **183.10 µs** per 101-point sensitivity grid, and **8.92/13.61 µs** for integration over precomputed exact/estimated equity. Five timed batches retain raw measurements and separate allocation peaks. These figures exclude equity computation and do not establish full decision latency or strategic strength. Sampling uncertainty is propagated through fixed affine models; opponent-model uncertainty is not estimated. V0.3B heads-up betting is completed; V0.3C settlement is completed, with later research gated. Existing nonblocking GitHub Actions Node.js 20 deprecation warnings remain; the runner forces these actions to Node.js 24. No workflow dependency upgrade or production optimization was included in release preparation.

## Responsible Use

Poker Pro AI is intended for artificial intelligence research, poker education, controlled simulations, completed-hand analysis, and authorized training environments.

Any external integration must respect applicable platform policies, fair-play requirements, and local regulations. Interactive deployment requires authorization from the environment owner.

A project license has not been selected. Third-party licenses remain separate; public redistribution requires a project license decision.

## Author

**Michel Habre**

Computer Science Student — Concordia University, Montréal, Canada

Interested in artificial intelligence, machine learning, algorithmic optimization, and software engineering.

[GitHub](https://github.com/MichelHabre) · [LinkedIn](https://www.linkedin.com/in/michel-habre-71bb3a327/)

---

*Building intelligence at the intersection of mathematics, strategy, and artificial intelligence.*
