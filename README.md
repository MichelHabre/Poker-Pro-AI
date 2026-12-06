# ♠️ Poker Pro AI

**An intelligent poker decision engine powered by mathematics, game theory, and machine learning.**

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Version](https://img.shields.io/badge/Version-0.1.0-blue)
![Status](https://img.shields.io/badge/Status-In%20Development-orange)
![Field](https://img.shields.io/badge/Field-Artificial%20Intelligence-purple)
![Tests](https://img.shields.io/badge/Initial%20Tests-11%20Passed-brightgreen)

---

## Overview

Poker Pro AI (PP) is an independent artificial intelligence research and engineering project focused on developing a professional-level No-Limit Texas Hold'em decision engine.

Unlike conventional rule-based poker bots, Poker Pro AI aims to combine mathematical reasoning, game-theoretic optimization, probabilistic modeling, self-play, and machine learning to make informed decisions in environments characterized by incomplete information and uncertainty.

The project's long-term ambition is to develop a strategically competitive, computationally efficient, and explainable poker intelligence system.

> The objective is not to predict the winning cards. It is to calculate the strongest possible decision with incomplete information.

## Project Objectives

- Develop a mathematically rigorous poker decision engine.
- Evaluate decisions through expected value and probabilistic analysis.
- Approximate Game Theory Optimal (GTO) strategies.
- Learn and improve through large-scale self-play.
- Model opponent behavior and strategic tendencies.
- Achieve low-latency decision inference.
- Support multiple independent input and output interfaces.
- Benchmark performance against established poker strategies and AI systems.

## System Architecture

Poker Pro AI follows a modular architecture that separates strategic intelligence from data acquisition, training infrastructure, and user interfaces.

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
    I --> J[Interactive Training Interface]
    I --> K[Hand Analyzer]
    I --> L[Future Interfaces]
    M[Training and Self-Play] --> G
```

The core engine is designed to remain independent of any specific interface or external language model.

## Core Intelligence

| Component | Purpose |
|---|---|
| Mathematical Engine | Equity, probability, combinatorics and expected value |
| Game Theory Engine | Equilibrium approximation and strategy optimization |
| Range Analysis | Probabilistic modeling of opponent hands |
| Opponent Modeling | Identification of behavioral and strategic patterns |
| Training Engine | Self-play and reinforcement learning |
| Decision Engine | Action evaluation and bet-size optimization |
| Input Adapters | Standardized game-state acquisition |
| API | Communication between the engine and external interfaces |

## Research Foundations

The project draws inspiration from advances in computational poker and imperfect-information game solving, including:

- Cepheus — Counterfactual Regret Minimization.
- DeepStack — Continual re-solving and neural value estimation.
- Libratus — Strategic abstraction and subgame solving.
- Pluribus — Superhuman multiplayer poker AI.
- ReBeL — Reinforcement learning combined with search.
- Student of Games — Generalized strategic learning.

Key research areas include:

- Counterfactual Regret Minimization (CFR)
- Monte Carlo simulations
- Nash equilibrium approximation
- Bayesian inference
- Reinforcement learning
- Neural policy and value estimation
- Imperfect-information games
- Decision-making under uncertainty

## Technology Stack

| Technology | Role | Status |
|---|---|---|
| Python | Core development | Active |
| Pytest | Automated testing | Active |
| Mypy | Static type checking | Active |
| GitHub Actions | Continuous integration | Configured |
| PokerKit | Poker simulation | Under evaluation |
| NumPy | Numerical computing | Planned |
| OpenSpiel | Game-theoretic algorithms | Planned |
| PyTorch | Machine learning | Planned |
| FastAPI | Engine API | Planned |
| Next.js | User interfaces | Planned |

## Development Roadmap

- [x] **V0.1 — Architectural Foundation**
  - Repository initialization
  - Modular project structure
  - Development standards
  - Automated testing infrastructure
- [ ] **V0.2 — Mathematical Foundation**
  - Card and deck representation
  - Hand evaluation
  - Equity and probability calculations
  - Expected value analysis
- [ ] **V0.3 — Poker Simulation Engine**
  - Complete game-state management
  - Betting mechanics
  - Stack and pot management
- [ ] **V0.4 — Strategic Intelligence**
  - Hand ranges
  - Position-aware strategies
  - Postflop analysis
- [ ] **V0.5 — Game Theory and Training**
  - CFR algorithms
  - Self-play environment
  - Strategy optimization
- [ ] **V0.6 — Advanced AI**
  - Neural networks
  - Opponent modeling
  - Adaptive strategies
- [ ] **V0.7 — Performance Optimization**
  - Strategic benchmarking
  - Inference optimization
  - Accuracy validation
- [ ] **V0.8 — API Development**
  - Standardized input and output
  - Independent interface communication
- [ ] **V0.9 — Interface Development**
  - Interactive poker training environment
  - Visual hand analysis
  - Decision explanation interface
- [ ] **V1.0 — Validated Engine Release**

## Performance and Validation

Poker Pro AI prioritizes measurable performance over unverified claims.

The engine will be evaluated using:

- Expected value loss
- Win rate in controlled simulations (bb/100)
- Strategy exploitability
- Equity calculation accuracy
- Legal-action correctness
- Inference latency
- Generalization to unseen scenarios

All critical mathematical and strategic components must undergo automated testing and independent validation before integration.

## Engineering Principles

**Accuracy.** Mathematical correctness is the foundation of strategic intelligence.

**Performance.** Efficient algorithms and optimized inference are fundamental design requirements.

**Modularity.** The engine must remain independent of its interfaces.

**Explainability.** Decisions should be supported by measurable strategic and mathematical reasoning.

**Reproducibility.** Training results and benchmarks must be independently verifiable.

**Scalability.** The architecture must support progressively more sophisticated models and training methods.

## Current Development Status

The project is currently at Version 0.1.

- Architectural foundation completed.
- 11 automated tests passed on Python 3.12.
- Static type checking passed.
- Dependency validation passed.
- Core poker intelligence implementation is the next milestone.

No trained strategic model or professional-level performance benchmark is available yet.

## Responsible Use

Poker Pro AI is intended for artificial intelligence research, poker education, controlled simulations, completed-hand analysis, and authorized training environments.

Any external integration must respect applicable platform policies, fair-play requirements, and local regulations.

## Author

**Michel Habre**

Computer Science Student — Concordia University, Montréal, Canada

Interested in artificial intelligence, machine learning, algorithmic optimization, and software engineering.

[GitHub](https://github.com/MichelHabre) · [LinkedIn](https://www.linkedin.com/in/michel-habre-71bb3a327/)

---

*Building intelligence at the intersection of mathematics, strategy, and artificial intelligence.*
