# ♠️ Poker Pro AI

**An intelligent poker decision engine research project pursuing mathematics, game theory, and eventually machine learning.**

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Version](https://img.shields.io/badge/Version-0.1.0-blue)
![Status](https://img.shields.io/badge/Status-In%20Development-orange)
![Field](https://img.shields.io/badge/Field-Artificial%20Intelligence-purple)
![Tests](https://img.shields.io/badge/Initial%20Tests-11%20Passed-brightgreen)

---

## Overview

Poker Pro AI (PP) is an independent artificial intelligence research and engineering project focused on developing a professional-level No-Limit Texas Hold'em decision engine.

Poker Pro AI aims to combine mathematical reasoning, game-theoretic optimization, probabilistic modeling, self-play, and machine learning to make informed decisions in environments characterized by incomplete information and uncertainty.

The project's long-term ambition is to develop a strategically competitive, computationally efficient, and explainable poker intelligence system. These are research objectives, not demonstrated capabilities.

**V0.1 contains architectural scaffolding and development tooling only. No playable engine, mathematical poker algorithms, strategy, trained model, API service, or user interface has been implemented.**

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

Poker Pro AI follows a modular architecture that separates strategic intelligence from data acquisition, training infrastructure, and user interfaces. The packages exist; their functional components remain future work.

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

Proposed capabilities; none are implemented in V0.1. Training and input/output components sit outside the core.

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
| Python | Core development | Requires 3.11+; locally validated on 3.12.16 |
| pytest | Automated testing | Active; 11 foundation checks |
| mypy | Static type checking | Active; strict checks on package scaffolding |
| GitHub Actions | Continuous integration | Configured for Python 3.11/3.13 on Linux; not yet executed |
| PokerKit | Poker simulation and hand evaluation | Conditionally recommended; not installed or independently validated |
| NumPy | Numerical computing | Future candidate; not selected or installed as a project dependency |
| OpenSpiel | Game-theoretic algorithms | Future candidate; not selected or installed as a project dependency |
| PyTorch | Machine learning | Future candidate; not selected or installed as a project dependency |
| FastAPI | Engine API | Future candidate; not selected or installed as a project dependency |
| Next.js | User interfaces | Future candidate; no website work authorized |

Runtime dependencies are currently empty. Prefer validated existing functionality over rebuilding it; PokerKit adoption is subject to the [existing evaluation and adoption gate](docs/decisions/0001-pokerkit.md). Avoid paid services and unnecessary dependencies.

## Development Roadmap

This summary follows the existing [development roadmap](docs/roadmap.md), which contains exit criteria and open decisions. Only V0.1 is approved. All later milestones are proposals requiring explicit approval; no V0.2A work has begun.

- [x] **V0.1 — Architectural Foundation**
  - Repository initialization and modular project structure
  - Development standards, testing infrastructure, and static typing
  - Research organization and preliminary PokerKit evaluation
- [ ] **V0.2 — Game Contracts and Simulator Evaluation**
  - Specify NLHE scope and typed observations/actions
  - Trial a simulator adapter with independent rule fixtures
  - Validate replay and hidden-information isolation; decide whether to adopt PokerKit
- [ ] **V0.3 — Mathematical Foundation**
  - Exact combinatorics on small cases and bounded Monte Carlo equity
  - Enumeration references, ties and multiway handling
  - Confidence intervals and reproducible seeds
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

Poker Pro AI prioritizes measurable performance over unverified claims. No poker performance results are available in V0.1.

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
python -m mypy
python -m pip check
```

Use `python3.12` instead if that is your installed supported interpreter. First installation requires network access. [pyproject.toml](pyproject.toml) is the package metadata authority; [requirements-dev.txt](requirements-dev.txt) pins the development environment, including transitive dependencies. Keep direct development pins aligned when updating. These pins are not a hash-verified supply-chain lock.

Existing documentation remains available:

- [Architecture](docs/architecture.md)
- [Development roadmap](docs/roadmap.md)
- [PokerKit decision record](docs/decisions/0001-pokerkit.md)
- [Validation record](docs/validation.md)
- [Permanent engineering instructions](AGENTS.md)
- [Research workspace](research/README.md)

## Current Development Status

The project is currently at Version 0.1.0.

- Architectural foundation completed.
- 11 automated foundation tests passed on Python 3.12.16 on macOS.
- Strict static type checking passed on six scaffold modules.
- Dependency validation passed.
- CI is configured; Python 3.11/3.13 and Linux execution are not yet verified.
- Game contracts and simulator evaluation are the next proposed milestone, pending approval.

The test badge is a static snapshot, not a live CI result. The checks cover packaging, imports, and architectural boundaries; they do not establish poker correctness. No trained strategic model or professional-level performance benchmark is available. No website, neural network, or training run exists.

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
