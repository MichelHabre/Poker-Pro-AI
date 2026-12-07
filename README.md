# ♠️ Poker Pro AI

**An intelligent poker decision engine research project pursuing mathematics, game theory, and eventually machine learning.**

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Version](https://img.shields.io/badge/Version-0.2.0--alpha.1-blue)
![Status](https://img.shields.io/badge/Status-In%20Development-orange)
![Field](https://img.shields.io/badge/Field-Artificial%20Intelligence-purple)
![Tests](https://img.shields.io/badge/Validation-See%20Report-brightgreen)

---

## Overview

Poker Pro AI (PP) is an independent artificial intelligence research and engineering project focused on developing a professional-level No-Limit Texas Hold'em decision engine.

Poker Pro AI aims to combine mathematical reasoning, game-theoretic optimization, probabilistic modeling, self-play, and machine learning to make informed decisions in environments characterized by incomplete information and uncertainty.

The project's long-term ambition is to develop a strategically competitive, computationally efficient, and explainable poker intelligence system. These are research objectives, not demonstrated capabilities.

**V0.2A is released as the v0.2.0-alpha.1 prerelease, adding standard cards, deterministic decks, and five/seven-card hand evaluation. The unreleased V0.2B feature adds probability and exact/Monte Carlo showdown equity. No playable betting engine, strategy, trained model, API service, or user interface has been implemented.**

> The objective is to evaluate decisions with incomplete information, rather than predict the winning cards. Optimality must be established for a specified game and method; it is not assumed.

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

Poker Pro AI follows a modular architecture that separates strategic intelligence from data acquisition, training infrastructure, and user interfaces. The packages exist; V0.2A implements card/deck primitives and a hand-evaluation adapter; V0.2B adds library-neutral probability, static ranges and showdown equity. Strategic and application components remain future work.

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

Long-term capabilities; V0.2A implements cards/decks/high-hand evaluation; unreleased V0.2B adds mathematical probabilities and showdown equity. Strategic systems remain future work. Training and input/output components sit outside the core.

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
| Python | Core development | Requires 3.11+; V0.2B locally validated on 3.11/3.12/3.13 |
| pytest | Automated testing | 168 normal checks plus one separately marked exhaustive test (V0.2B review branch) |
| mypy | Static type checking | Active; strict checks on core and adapter modules |
| GitHub Actions | Continuous integration | V0.1 passed on Linux 3.11/3.13; V0.2B uses 3.11/3.12/3.13 and exhaustive validation on 3.12; final feature CI required before merge |
| PokerKit | Poker simulation and hand evaluation | 0.7.8 adopted for hand evaluation behind an adapter; simulator adoption remains pending |
| NumPy | Numerical computing | Future candidate; not selected or installed as a project dependency |
| OpenSpiel | Game-theoretic algorithms | Future candidate; not selected or installed as a project dependency |
| PyTorch | Machine learning | Future candidate; not selected or installed as a project dependency |
| FastAPI | Engine API | Future candidate; not selected or installed as a project dependency |
| Next.js | User interfaces | Future candidate; no website work authorized |

Mandatory runtime dependencies remain empty; the optional `evaluation` extra pins PokerKit 0.7.8, also included in development requirements. Prefer validated existing functionality over rebuilding it; PokerKit adoption is subject to the [existing evaluation and adoption gate](docs/decisions/0001-pokerkit.md). Avoid paid services and unnecessary dependencies.

## Development Roadmap

This summary follows the existing [development roadmap](docs/roadmap.md), which contains exit criteria and open decisions. V0.1 and V0.2A are released. V0.2A completed formal review and release. V0.2B is implemented under authorization and awaiting final approval; V0.2C and later work require separate approval.

- [x] **V0.1 — Architectural Foundation**
  - Repository initialization and modular project structure
  - Development standards, testing infrastructure, and static typing
  - Research organization and preliminary PokerKit evaluation
- [x] **V0.2A — Cards, Decks and Hand Evaluation (v0.2.0-alpha.1 prerelease)**
  - Standard 52-card representation, parsing, deck operations and 1,326/169 starting-hand partition
  - Library-neutral five/seven-card evaluation through PokerKit
  - Exhaustive five-card validation, independent seven-card checks, and measured benchmarks
- [ ] **V0.2B — Probability and Equity (implemented, final approval pending)**
  - Exact combinatorics, hypergeometric/physical draw-completion events
  - Exact and reproducible Monte Carlo common-pot equity, including multiway ties
  - Static weighted ranges, correct joint conditioning, budgets, uncertainty and measured calibration
- [ ] **V0.2C — Expected Value and Pot Odds (proposed)**
  - Independently derived formulas, explicit assumptions and validation
- [ ] **V0.3 — Simulator and Typed Game-State Contracts (proposed)**
  - NLHE scope, observations/actions, independent betting/payout fixtures
  - Replay, hidden-information isolation and simulator adoption decision
- [ ] **V0.4 — Game Theory Foundation**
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

## Performance and Validation

Poker Pro AI prioritizes measurable performance over unverified claims. No strategic performance results are available. [V0.2B validation](docs/validation-v0.2b.md) records exact equity, sampling calibration and local performance: about 0.210 s for 990 unknown-opponent river outcomes; 100,000 Monte Carlo samples took about 21 s heads-up and 32 s multiway on the measured M4 Max workload. These are single local warm measurements, not inference guarantees. V0.2A evaluator microbenchmarks and correctness evidence are in the [validation report](docs/validation-v0.2a.md).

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
python -m pip check
# Optional local research measurements (bounded, may take several minutes):
python scripts/benchmark_equity.py --counts 1000,10000,100000
python scripts/calibrate_equity.py
```

Use `python3.12` instead if that is your installed supported interpreter. First installation requires network access. [pyproject.toml](pyproject.toml) is the package metadata authority; [requirements-dev.txt](requirements-dev.txt) pins the development environment, including transitive dependencies. Keep direct development pins aligned when updating. These pins are not a hash-verified supply-chain lock.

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
- [Research workspace](research/README.md)

## Current Development Status

The latest release is [**v0.2.0-alpha.1 — Cards, Decks & Hand Evaluation**](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.2.0-alpha.1), an approved **prerelease**. Implementation [PR #1](https://github.com/MichelHabre/Poker-Pro-AI/pull/1) was merged with full history preserved. Python package metadata uses the equivalent PEP 440 version **0.2.0a1**. The earlier v0.1.0 tag remains unchanged.

- Initial 106 normal tests passed on macOS Python 3.11.18/3.12.16/3.13.18. The formal review adds an optional-dependency regression check: **107 normal tests plus one slow test** for the V0.2A release.
- The slow test independently checked all 2,598,960 five-card hands and matched the exact distribution on Python 3.12.16.
- 10,000 seeded seven-card hands matched an independent best-of-21 reference; 10,000 suit relabelings preserved strength.
- Strict typing and dependency validation passed. Remote checks passed on Linux Python 3.11/3.12/3.13, including exhaustive validation on 3.12. See the [release notes](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.2.0-alpha.1) for merged-main and tag CI links.
- V0.2B is implemented on `feature/v0.2b-probability-equity`, pending final approval and unreleased. Current suite: **168 normal tests + one exhaustive slow test**. Package metadata remains 0.2.0a1 until release approval; intended next version is v0.2.0-alpha.2 / 0.2.0a2.
- No V0.2C work, website, neural network, CFR, strategic action model, API or training run exists.

All **7,462** distinct comparison values were validated. Review checks also verify their complete ordering against PokerKit. Total paid-service expenditure: **$0**. Historical warm measurements on macOS arm64 / Python 3.12.16 were **6.37 µs/five-card hand** and **96.27 µs/seven-card hand**, using five batches of 2,000 hands. These are median batch means, not per-request latency percentiles or large-scale simulation throughput. Cold startup, memory and concurrency remain unmeasured.

See the [V0.2A validation report](docs/validation-v0.2a.md) for commands, measurements and limits. Sampled seven-card checks are not exhaustive validation of all seven-card sets, and evaluator correctness is not evidence of strategic strength.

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
