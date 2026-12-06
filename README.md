# Poker Pro AI (PP)

Poker Pro AI is a long-term research project to build an independent, mathematically
rigorous, professional-level No-Limit Texas Hold'em decision engine. Planned methods
include probability, game theory, counterfactual regret minimization (CFR), self-play,
and eventually machine learning. Professional strength is an objective, not a result.
No strategy, probability estimator, solver, or performance claim exists in V0.1.

## V0.1 scope

This repository establishes packaging, architectural boundaries, automated checks,
a development roadmap, and research organization. It contains no playable engine,
website, neural network, or training run. Later milestones require explicit approval.
Interactive use is restricted to environments where the operator has authorization.
Offline analysis and simulations are primary intended uses.

## Local setup (macOS)

Install a free Python 3.11+ interpreter if needed; macOS's system Python may be older.
Use a virtual environment. No paid service, account, or API key is required.

```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pip install --no-build-isolation --no-deps -e .
python -m pytest
python -m mypy
```

The pinned requirements are the development environment baseline for Python 3.11+.
Runtime dependencies are empty. `pyproject.toml` is the package metadata authority;
keep its direct development pins aligned with `requirements-dev.txt`. Dependency
updates must be deliberate and checked on supported CI interpreters. These pins
are not a hash-verified supply-chain lock. First installation needs network access.

## Structure

```text
src/poker_pro_ai/
  core/          domain, mathematical reasoning, decision contracts (future)
  adapters/      external input and simulation-library translation (future)
  training/      experiments and self-play orchestration (future)
  api/           application entry points and serialization (future)
  interfaces/    CLI or other presentation clients (future)
tests/           architecture checks; future unit and integration tests
research/        paper index, dataset provenance, algorithm specifications
docs/           architecture, roadmap, dependency decision, validation record
```

Read [architecture](docs/architecture.md), [roadmap](docs/roadmap.md),
[PokerKit evaluation](docs/decisions/0001-pokerkit.md), and
[contributor instructions](AGENTS.md). Validation evidence is in
[docs/validation.md](docs/validation.md). No project license has been selected;
third-party licenses remain separate, and public redistribution needs a license decision.
