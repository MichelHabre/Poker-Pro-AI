# v0.3.0-alpha.1 — Game-State Architecture & Simulator Feasibility

Official GitHub **prerelease**, Python package **0.3.0a1**. V0.3A is complete;
production simulator adoption and V0.3B remain unauthorized. No complete betting
engine, multiway runtime, production settlement/replay engine or trained strategic
policy is implemented. PP remains a pre-1.0 research project; no strategic strength,
professional-level performance or GTO convergence is established.

## Implemented foundation

- Immutable validated GameConfig, typed stable player/clockwise seat identifiers,
  initial stacks/blinds/button, integer chip label, variant/rules/schema versions.
  Heads-up-first cash research, default 100 BB, zero rake; **2–9-seat support is
  structural, not implemented multiway simulation**.
- Typed public player/table, private hand, omniscient state, public game and
  individual observation contracts; 52-card partition, duplicate/phase/board/burn
  checks and chip conservation. All-in/escrow derived, not mutable duplicates.
  Terminal snapshots await settlement. Structural consistency does not prove
  reachability or executable betting legality.
- Fold/check/call/bet/raise contracts: call/bet are additional chips; raise is
  total current-street commitment. Future requests/legal bounds/history/errors/
  transition results and a proposed privileged Simulator protocol only.
- Validated selected-field observation projection, immutable nested public values,
  own cards and explicitly exposed showdown hands. Hidden opponents, burns,
  undealt cards/deck order, seed/RNG and omniscient references stay out of policies.
- Written versioned [cash-game NLHE rules](game-rules-v1.md), with primary references,
  access dates and explicit research/house conventions. Existing cards, Deck,
  evaluator and mathematical contracts reused; core remains standard-library-only.

## PokerKit feasibility and owner-reviewed recommendation

Pinned optional PokerKit 0.7.8 remains approved **for hand evaluation only**.
Research scripts inspect its actual source and execute bounded, explicit-card
fixtures. Independently derived expectations cover HU positions/minimum raises,
fold/uncalled return, board tie, side-pot layers and payouts, short/full/cumulative
reopening, short opening after check, odd chips, deepcopy isolation and explicit
complete-hand replay. This is not full simulator certification or production adoption.

Two confirmed PP-rule mismatches remain:

1. Blinds 1/2, BB starting stack 1: PP nominal call 2/minimum raise 4; PK call 1/raise 3.
2. Five contributions of 1, three tied winners: PP stacks [9,9,11,11,10]; PK
   [9,9,12,10,10], allocating both remainder chips to its first winner.

Initialization and reserved-card helpers consume global RNG, including selected
explicit-card paths. The expanded review regression caught this distinction.
The research harness records consumption and preserves ambient RNG at fixture/
complete-hand boundaries; its scoped shuffle patch and global save/restore are
single-threaded research, **not a concurrency-safe production solution**.
Upstream state is mutable/omniscient; a small deepcopy trial is not persistent-tree
or general replay support. MIT/no declared runtime dependencies were inspected;
PP's project license remains undecided.

The gated hybrid described in [ADR 0004](decisions/0004-simulator-feasibility.md) is
**owner-approved for further investigation only**. PP owns rules, contracts,
observation boundaries, accounting and reproducibility. Future production adoption
must independently resolve both rule gaps, global RNG/concurrency, stable player/
seat mapping, action amounts, state/history, atomic invalid-action rejection,
hidden-information isolation, deterministic replay and branching/training suitability.
Never silently change PP rules or use production monkeypatching/global save-restore
as a purported concurrency solution. If no clean adapter passes, consider another
provider or a narrowly justified independent simulator. No resolutions are
implemented in this publication phase.

## Validation

**449 normal tests**: all 305 released baseline tests retained, 144 added contract/
feasibility cases. Strict mypy covers **19 production modules and eight scripts**;
Python **3.11,3.12,3.13** CI and isolated core-only wheel validation retained.
Release preparation also validates optional-PokerKit wheel installation. Hidden-card/
burn/deck/seed metamorphic observation tests cover every board phase; legitimate
public/own-card changes do change observations. Invalid identities, amounts,
configurations, contributions/phases, exposures and mutable input forms are rejected.

Unchanged exhaustive validation checks all **2,598,960 five-card hands**, exact
category/full-key distribution and complete ordering of all **7,462** comparison
values. Independent sampled seven-card, equity and EV references remain covered.
No old report/reference/raw artifact is replaced. Detailed local and final remote
results: [validation report](validation-v0.3a.md) and official release evidence below.

## Historical V0.3A measurements, no new performance claim

Apple M4 Max, 36 GiB, macOS 15.7.3 arm64, CPython 3.12.16, PokerKit 0.7.8. Each row uses
20 warmups and five 500-operation batches; median batch means, discarded results.
Separate 100-operation peak traced Python allocations are not RSS or large-tree
memory budgets. Source fingerprints, batches, fixture outputs, metadata and precise
inclusion boundaries: [raw artifact](benchmarks/v0.3a-macos-python312.json).

| Workload | Median batch mean |
| --- | ---: |
| Snapshot construction, 2/9 players | 25.851 / 40.560 µs |
| Snapshot validation, 2/9 players | 10.042 / 10.957 µs |
| Observation including validation, 2/9 players | 12.493 / 14.362 µs |
| PK research initialization | 16.428 µs |
| PK isolated raise transition | 8.013 µs |
| Explicit complete checkdown/replay | 1.529707 ms (~654 operations/s) |
| Deepcopy small dealt PK state | 139.055 µs |

Transition-only excludes per-operation initialization/deal and includes timer
overhead. Complete-hand includes upstream init/explicit deals/burns/actions/
evaluation/settlement and research RNG preservation; excludes initial random
shuffle, PP conversion, policy, network and training. Copy uses a small dealt
snapshot. No cold-import/percentile/concurrency/tree-scaling or sustained training
throughput claim. No benchmarks rerun or optimizations made during publication.
Historical **~95% evaluator profiling bottleneck** remains; **full decision latency
is unestablished**.

## Known limits and next approval gate

Production simulator adoption unresolved; short-BB/odd-chip mismatches; global RNG
and research-only preservation; mutable upstream state; unmeasured large-tree
branching. No complete betting, legal-action generation, production payouts,
complete deterministic replay or trained strategy. Snapshot accounting/history
cannot establish betting legality; public betting events are not a full replay log.
Independent seven-card validation remains sampled. Undecided project license and
existing nonblocking Node.js action deprecation warnings remain.

[V0.3B prerequisites](roadmap.md) are documented planning only: final architecture
choice, rule-gap plan, private RNG isolation, per-player reopening/betting metadata,
independent transition fixtures, atomic rejection and explicit heads-up runtime
boundaries. No implementation or V0.3B is authorized by this release.

## Preserved publication evidence

- [Implementation PR #9](https://github.com/MichelHabre/Poker-Pro-AI/pull/9), approved
  head 178298fa1d27049b263d601092617290dd6d8886, merge
  c0378bfb2b77c186245e6fb6a92b401f0a11466b, all six commits preserved.
- [Implementation branch CI](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/47997739805),
  [PR CI](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/47997843028),
  [implementation merged-main CI](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/48112380748).
- [Validation](validation-v0.3a.md), [ADR 0004](decisions/0004-simulator-feasibility.md),
  [rules](game-rules-v1.md), [raw benchmarks](benchmarks/v0.3a-macos-python312.json),
  [architecture](architecture.md), [roadmap](roadmap.md), [changelog](../CHANGELOG.md).
- [Official prerelease record](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.3.0-alpha.1)
  supplies release-preparation PR/commits, final validated release commit and
  final-main/tag CI links/results after all post-commit checks pass.

All five previous annotated tags and all existing releases, implementation/release commits, PRs,
formal rules, mathematical reports/references and original benchmark/calibration
artifacts remain preserved. No force-push/history rewrite, PyPI upload, production
simulator adoption or V0.3B. **Total paid-service expenditure: $0.**
