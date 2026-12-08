# V0.3A — Game-State Architecture and Simulator Feasibility

Historical implementation/validation snapshot (superseded by the publication follow-up below).
Date: 2026-12-08. Status: implementation/local validation and PR review preparation;
not merged/released. Branch `feature/v0.3a-game-state`, base validated v0.2.0 commit
`1f1956abd931bf2325cdf6714154b3c838f8de6c`. Package stays **0.2.0**. Intended release
after separate final approval: v0.3.0-alpha.1 / Python 0.3.0a1. No V0.3B work.

## Implemented contracts and assumptions

- `game_config`: immutable opaque PlayerId, clockwise SeatId, SeatConfig, GameConfig;
  occupied seats 2–9, unique stable identities, configurable stacks/blinds/button,
  declared chip unit, variant/rules/schema identifiers. Default 100 BB, zero rake.
  Exact integers reject bool/float/negative amounts; supply capped at 2^63−1.
  These limits describe valid configurations, not implemented multiway execution.
- `game_actions`: typed fold/check/call/bet/raise, amount conventions, revision-checked
  requests, legal-action bounds, public history events, fixed validation error codes.
  Calls/bets carry additional chips; raises carry total current-street commitment.
  All-in is an outcome from stack exhaustion, never an ambiguous extra action.
- `game_state`: frozen/slotted public player/table, private hand, omniscient snapshot,
  public game and individual observation records; explicit phases/terminal reasons.
  Derived escrow/all-in avoid mutable duplicate state. Contribution consistency,
  identity/order, board/phase, whole-deck disjoint partition and burns are checked.
  Terminal snapshots are pre-settlement escrow, not final payouts.
- `Simulator` is a proposed privileged structural protocol only. No production
  initialization, transition engine, legal-action generator or settlement exists.
  Reuse Card and caller-owned Deck; no duplicated evaluator or mathematical code.

See [formal rules](game-rules-v1.md) and [architecture](architecture.md). Rules v1
select standard cash Hold'em, heads-up-first, no unusual blind/ante variants, fixed
odd-chip convention and nominal full bring-in on short blinds. Sources/access dates
are recorded, with tournament authority separated from PP cash conventions.

## Hidden-information boundary

`observe` validates a SimulatorState then selects only immutable public TableState,
explicitly revealed terminal showdown hands, and the observer's own hole cards.
No omniscient reference, hidden opponent, undealt/burned cards, deck order, seed,
private RNG or freeform debug metadata crosses that boundary. Public immutable
values may be shared safely. Repr of omniscient snapshots redacts private fields;
serializing an omniscient dataclass directly is privileged, not an observation API.

Tests change opponent cards, burn cards, undealt ordering and seed over 25 seeds
at each of preflop/flop/turn/river: observations, nested dataclass projections and
repr remain equal. Legitimate own/public changes do change observations. Distinct
observers have different private hands and identical public views. Tests reject
unknown observers, contradictory revealed hands, duplicate physical cards, malformed
amounts/configurations, invalid phases, histories and actor identities. Frozen
nested values reject mutation; dependency tests and core-only wheel smoke cover
the new contracts without PokerKit.

This is structural validation, not proof of betting reachability. Action order,
minimum raises, per-player reopening, system-event history, round closure, uncalled
returns and payouts require later engines. History amounts cannot yet be reconciled
to contributions without future blind/deal/return events. No adversarial Python
reflection/pickle security boundary is claimed; validate untrusted wire data in a
future authorized adapter. No public network serializer is introduced.

## Independently derived feasibility fixtures

Research script: `python -m scripts.simulator_feasibility`; production imports none
of it. All expected financial values are derived by hand, independently of PokerKit.
The current prototype checks selected two-, three-, four- and five-player paths;
it does not certify arbitrary multiway simulation.

| Fixture | Independent expectation / observed result |
| --- | --- |
| HU position and minimum raises | PK BB index0/SB index1; first actor1, bets[2,1]; raise-to6 -> [2,6], next min10; postflop actor0 |
| Fold / unmatched return | [201,199], total400, no showdown |
| HU royal-board split | [200,200] |
| Three-way 50/100/200 | 100 returned; main150 eligible0/1/2; side100 eligible1/2; AA/KK/TT end[150,100,100] |
| Short and full all-ins | 10->14 does not reopen full increment8; 10->18 reopens, next min26 |
| Cumulative shorts | 10->14->18 reopens original bettor, next min26 |
| Check then short opening | After check, short all-in1 at BB2 permits raise-to3 |
| Single odd chip | [9,11,10], first eligible clockwise from button receives remainder |
| Short BB **mismatch** | PP nominal call2/min raise4; PK call1/min raise3 for blinds1/2, BB stack1 |
| Two odd chips **mismatch** | Five chips, three tied winners: PP[9,9,11,11,10], PK[9,9,12,10,10] |
| Branch / replay | Deep-copied child mutates independently; repeated explicit complete-hand operation logs equal |

The two mismatches are documented adoption blockers, not failures concealed by
changing expected PP outcomes. The test asserts the observed upstream difference
and labels it as such. Selected voluntary free folds generate explicitly captured
warnings. Automatic card dealing is disabled, burns/cards explicit, cash mode and
single runout selected. A scoped **research-only global no-shuffle patch** avoids
upstream RNG consumption during initialization. Full-fixture auditing confirmed
reserved-card helpers still consume global RNG with explicit cards; the harness
records this and restores ambient RNG around fixtures/complete-hand replay. Global
save/restore is not thread-safe or a production RNG solution. Installed source inspection shows global shuffle and mutable omniscient
state. Source hash, exact metadata, fixtures and measurements remain in the raw JSON.

[ADR 0004](decisions/0004-simulator-feasibility.md) compares A: PokerKit adapter,
B: independent PP simulator and C: PP-owned contracts plus gated optional adapter.
Recommendation is C for a **reviewed further trial**, not adoption. Resolve short-BB,
multiple remainders, RNG isolation, full history and atomic mapping before adoption.
Do not custom-build solely to avoid a dependency; do not patch upstream production
behavior silently. PokerKit 0.7.8 remains adopted only for existing hand evaluation.

## Automated validation

All **305 prior normal tests** remain. **144 new cases** produce **449 normal tests**,
plus the unchanged separately marked exhaustive test. Strict mypy covers **19
production modules and eight scripts**. No optional pin or mandatory dependency
changed. CPython 3.12.16 local suite, typing, dependency and core-only installed-wheel
checks passed. Normal suite: **449 passed, one slow deselected in 9.98s**;
slow suite: **one passed, 449 normal deselected in 24.09 s**. Fresh isolated
core-only wheel and optional-PokerKit installed-wheel smoke checks passed at package
version 0.2.0. Final remote matrix results are recorded in the PR follow-up.

Retained exhaustive validation enumerates **2,598,960** five-card hands, exact full
comparison keys, **7,462** distinct comparison values and complete ordering. Counts:
straight flush40, quads624, full house3744, flush5108, straight10200, trips54912,
two pair123552, pair1098240, high card1302540. Existing independent sampled seven-
card/suit relabelings, equity references/calibration and decision-math references
remain intact. Feasibility fixtures are independent hand arithmetic, not a second
complete simulator/evaluator or exhaustive legal game-tree reference.

```sh
python -m pytest
python -m pytest -m slow -s
python -m mypy
python -m mypy scripts/*.py
python -m pip check
python -m scripts.simulator_feasibility
python -m scripts.benchmark_game_state
# Clean installed core: python -I scripts/smoke_distribution.py --expected-version 0.2.0
```

## Measured resource assessment

[Raw measurements](benchmarks/v0.3a-macos-python312.json): Apple M4 Max, 36 GiB,
macOS 15.7.3 arm64, CPython 3.12.16, PokerKit0.7.8. Recorded source revision
`977bc5b` plus per-source SHA256; dirty-tree metadata identifies unpublished docs/raw
artifact, not missing benchmark code. No concurrent regression workload during this
final benchmark. Each row: 20 warmup operations, **five batches of 500**, median
batch mean. GC/default process settings unchanged. Throughput is reciprocal mean,
not a separately tested sustained load; no p95/p99, cold-import or scaling claim.
Separate instrumentation: maximum traced Python allocation peak among 100 isolated
operations, discarded results. Peaks are not RSS or a byte budget for tree search.

| Workload | µs/op median batch mean | ops/s | Traced peak bytes |
| --- | ---: | ---: | ---: |
| Two-player snapshot construction (incl config/cards) | 25.851 | 38,683 | 7,614 |
| Nine-player snapshot construction | 40.560 | 24,655 | 9,819 |
| Validate two-player snapshot | 10.042 | 99,579 | 3,336 |
| Validate nine-player snapshot | 10.957 | 91,262 | 3,336 |
| Two-player observation, incl full validation | 12.493 | 80,044 | 3,416 |
| Nine-player observation, incl full validation | 14.362 | 69,631 | 3,416 |
| PK initialization, no-shuffle research patch | 16.428 | 60,873 | 11,247 |
| PK raise-to6 transition only | 8.013 | 124,793 | 1,320 |
| PK complete explicit checkdown/replay | 1,529.707 | 654 | 40,944 |
| Deepcopy dealt PK state | 139.055 | 7,191 | 34,200 |

Transition-only setup/init/deal is excluded per operation; each transition timer
includes perf_counter overhead. Complete-hand includes init, explicit holes/burns/
board, actions, comparison and settlement by upstream; it excludes PP conversion,
observation/policy decisions, initial random deck shuffling, network and training.
Reserved-helper calls and research ambient-RNG save/restore overhead are included. Copy timing
uses only a small dealt snapshot, not deep-tree/history growth. Replay timing is the
complete explicit fixed hand rerun, not a general replay engine. Contract nine-seat
measurements are not nine-player game throughput. No production optimizations made.

Historical ~95% evaluator profiling bottleneck remains as previously measured;
this study does not reprofile full equity. Full decision latency and large-scale
training throughput remain unestablished. Retain [future candidates](future-optimizations.md).

## Critical review and limits

A final expanded RNG regression initially failed: initialization was isolated by
the scoped shuffle patch, but explicit full fixtures consumed global RNG via
reserved-card helper shuffling. Corrected the research harness to record that
upstream behavior and restore ambient RNG at fixture/complete-hand boundaries;
retained a regression confirming both facts. This does not solve production RNG
isolation or make the process-global research tools safe for concurrency. Final
benchmarks were rerun after the correction, including save/restore overhead.


Review added stronger preflop contribution equality, showdown-only revelation and
folded-hand restrictions before the first contract commit; these prevent ambiguous
snapshot states. Two final regression cases guard nonconstant projection and
contradictory showdown exposure. Research script import layout was made a package
so strict mypy resolves it once; no production import workaround introduced.

No defect was found or changed in released mathematical modules. No new simulator
provider is integrated. Rules fixtures exposed two upstream convention gaps;
neither is silently fixed, ignored or called full simulator validation. Future
per-player reopening fields and system-event/settlement accounting need reviewed
schema additions. Project license is undecided; existing nonblocking Node.js Actions
deprecation warnings persist. No strategic strength, trained intelligence, GTO
convergence, behavioral model, production simulator or training readiness is claimed.
All previous tags/releases/reports/ADRs/references/raw artifacts are preserved.

Total paid-service expenditure: **$0**. Final approval is required before merging,
version bump/tag/release or V0.3B. Owner decisions: simulator approach, rule-gap
resolution and safe RNG isolation; no blocker to reviewing these V0.3A contracts.


## Final approval and publication follow-up

Final technical/publication approval was granted at implementation head
`178298fa1d27049b263d601092617290dd6d8886`, following independent GitHub source
inspection, formal rules review, ADR 0004 and successful remote logs. All six
branch/PR jobs passed on Python 3.11/3.12/3.13: [branch CI](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/47997739805),
[PR CI](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/47997843028).
[PR #9](https://github.com/MichelHabre/Poker-Pro-AI/pull/9) merged as
`c0378bfb2b77c186245e6fb6a92b401f0a11466b`, retaining all six implementation commits.
[Implementation merged-main CI](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/48112380748)
passed all three Python jobs before release-preparation merge; the release record supplies the
final status, release-preparation PR/commit and final-main/tag run links.

A separately validated release PR updates package version to **0.3.0a1**, installed-
version assertions, CI wheel smoke version and documentation only. Production core,
formal rules, research algorithms and every original raw artifact/reference remain
unchanged from the approved head. Original report text above is retained as
historical evidence; its old metadata/gates are superseded here. No benchmark is
rerun or performance improvement claimed during publication.

The hybrid recommendation is owner-approved for further investigation only;
PokerKit remains approved solely for hand evaluation. All rule/RNG/mapping/replay/
atomicity/information/branching gates remain unresolved for production adoption.
Structural 2–9-seat snapshots do not implement multiway game execution or betting
legality. Research global patches/save-restore are not concurrency-safe production
solutions. [Next-milestone prerequisites](roadmap.md) are planning only, not permission
to implement V0.3B. All existing simulator limitations, historical ~95% evaluator
bottleneck, unestablished full latency, undecided license and Node.js warnings remain.

The [official v0.3.0-alpha.1 prerelease](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.3.0-alpha.1)
retains exact final release/CI evidence and release-phase validation results. Preserve
all five earlier tags and all existing releases, implementation commits, PRs, reports, references and
raw benchmark/calibration artifacts. Total paid-service expenditure: **$0**. No PyPI
publication, production simulator adoption/optimization or V0.3B work is authorized.


Release-preparation local recheck (macOS arm64, CPython 3.12.16): **449 normal tests
passed in 9.78 s**, one slow deselected; **one exhaustive test passed in 23.22 s**,
449 normal deselected. Exact category distribution and all 7,462 values/order
matched. Strict mypy passed (19 production modules/eight scripts); pip check found
no broken requirements. Fresh core-only and optional-PokerKit installed-wheel smoke
checks both passed with installed package **0.3.0a1**. Relative documentation links,
whitespace and original benchmark source hashes were checked. No new benchmark.
