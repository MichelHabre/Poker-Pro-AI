# v0.3.0-alpha.4 — Complete Simulation & Deterministic Replay

Approved V0.3D prerelease; Python package **0.3.0a4**. This is a complete simulator
within the supported **heads-up cash research scope**, not a trained strategic engine.
No professional strategic performance, GTO convergence or training readiness is claimed.
Total paid-service expenditure: **$0**. No PyPI publication.

## Implementation and architectural decisions

PP owns immutable full-hand orchestration. Full-hand schema 1 composes unchanged
physical game schema 1, betting schema 2 and settlement schema 1 under unchanged
`nlhe-cash-v1`: zero rake, single board/deck, integer chips, exactly two occupied
seats for executable betting. General 2–9-player settlement mathematics remains
independently available; this does not implement multiway betting.

Explicit 52-card initial decks are authoritative for replay; seeded initialization
uses private randomness. Existing blind posting/private dealing is composed with
automatic preflop/flop/turn/river progression, burns, automatic all-in runouts and
fold/showdown settlement. Normal execution derives postflop origins internally.
Automatic progression preserves card partitions and integer chip conservation.
Complete cumulative cross-street refunds are reconciled against gross spending and
net commitments before settlement. Final ledgers contain **absolute balances**, not
additive commands for a mutable external bankroll.

Caller-owned namespaced hand identities and branch labels identify operational
histories. Public-history bindings exclude hidden-card-derived information; bindings
are not authentication. Invalid actions reject atomically. Immutable branching and
complete typed public/privileged histories preserve independent siblings. Selected
public/player observations isolate hidden hands, deck, burns, seed and metadata;
policy-facing failures expose fixed safe errors rather than privileged exceptions.

Versioned bounded JSON replay uses a fixed type registry, exact fields, explicit
inputs and accepted commands. Actual replay invokes the compatible deterministic
HandEvaluator and recomputes system/evaluation evidence. Cached outputs support
structural/provenance audit, not independent semantic verification. Partial replay
requires explicit opt-in. Evidence comparison detects inconsistencies but is not
cryptographic authentication against coherent replacement of an entire document.
Metadata is caller-attested. The encoder/decoder resource-limit asymmetry discovered
during review was corrected in 11329af with six regression cases.

PokerKit 0.7.8 remains behind the library-neutral HandEvaluator port for hand
evaluation and bounded research comparison only. Core production remains standard
library only; no full PokerKit simulator adoption or new runtime dependency.

Approved specifications:
[ADR 0007](decisions/0007-full-hand-replay.md),
[lifecycle schema 1](lifecycle-v1.md), [replay format 1](replay-format-v1.md),
[architecture](architecture.md), [unchanged rules](game-rules-v1.md).
ADRs 0004–0006, all prior production modules and historical evidence are preserved.

## Validation

- **720 passing normal tests**, plus retained exhaustive validation of all
  **2,598,960 five-card hands** and **7,462 distinct fully ordered comparison values**.
- Strict mypy: **28 production modules and 16 scripts**. Python **3.11, 3.12, 3.13**
  remote CI, core-only and optional-PokerKit installed-wheel smoke validation.
- Durable synthetic fold/checkdown replay fixtures retain their original CPython
  3.12.16/source provenance. The same JSON files are loaded and reserialized on
  all three supported Python runtimes; these are artificial fixtures, not private hands.
- Independent primitive card-deal/cashflow reference, independent best-of-21
  seven-card ranking and unit-height settlement reference; four bounded PokerKit
  differential comparisons. Reference coverage is not a complete independent
  legal-history oracle or exhaustive NLHE exploration.
- Bounded tree: **36 configurations, 220 nodes, 184 accepted edges, 228 injected
  rejections, 144 terminal hands** (76 folds/68 showdowns) and complete replays.
- Seeded randomized validation: **100 complete hands, 395 actions, 1,185 injected
  rejections, 96 wrong-sibling rejections, 292 replay comparisons**, 36 folds/64
  showdowns. Explicit caps, seeds, source hashes and all methodology remain in the
  [technical validation report](validation-v0.3d.md) and
  [raw validation artifact](benchmarks/v0.3d-full-hand-validation.json).

Approved-head CI: [branch](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/48194479445),
[PR](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/48194695206): all six jobs
successful. Each runtime passed 720 normal tests; Python 3.12 exhaustive tests passed
in both workflows (81.62 s / 76.96 s). Final release-preparation, merged-main and tag
CI identifiers/results are retained in the official release record below; these
post-commit results are not inferred from the approved implementation runs.

Implementation merged-main [CI 48197091993](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/48197091993)
passed all three jobs (720 normal tests each; exhaustive Python 3.12 passed in
81.72 s). Local release checks on CPython 3.12.16 passed 720 normal tests in
11.71 s and the exhaustive test in 24.34 s, strict typing (28/16), dependency check
and clean installed-wheel smoke in both modes at 0.3.0a4.

## Measured performance and methodology

Historical raw measurements are preserved unchanged at source **7ee0444**, including
file fingerprints. Environment: **Apple M4 Max, 36 GiB RAM, macOS 15.7.3 arm64,
CPython 3.12.16, PokerKit 0.7.8**, PP PokerKit evaluator identity 1. Stacks 200/200,
blinds 1/2, button 0, prepared microbenchmark deck seed 17. Normal API audits and
output construction are included. Prepared inputs are excluded except initialization;
actual evaluation is included where named. Serialization audits cached evidence;
actual replay reevaluates. Default GC, single process, discarded operation outputs.

| Workload | Measured median |
| --- | ---: |
| Complete checkdown, observations and actual evaluation | 14.342 ms |
| Preflop all-in and full runout, actual evaluation | 1.328 ms |
| JSON parse and complete actual replay | 8.995 ms |
| Initial immutable fork, including audit | 156.451 µs |
| Branch after 90 actions | 127.230 ms |
| Corresponding 90-action audit | 120.721 ms |
| Sustained fixed-schedule complete simulation | 67.98 hands/s |
| Retain 100 forks, parent histories 0 / 90 | 62.5 / 332.6 kB incremental traced allocations |

Ordinary operations use 10 warmups, five batches of 30 operations and 10 separate
tracemalloc samples. Long histories use three warmups, five batches of three, three
allocation samples. Timings are medians of batch means, not latency percentiles.
Sustained workload uses 10 warmups and three batches of 300 fresh caller-owned hand
IDs across 32 prepared decks; includes initialization, observations, eight checkdown
actions, audits, evaluation and settlement, excludes JSON/full replay/training.
Fork memory excludes prepared parents and is Python tracemalloc, not process RSS.
No concurrency, cold-start, large-tree or training-throughput claim is supported.
See [all raw timings and allocation methodology](benchmarks/v0.3d-macos-python312.json)
and [technical interpretation](validation-v0.3d.md).

Full-history reconstruction can be **quadratic per orchestration call and potentially
cubic across repeated long paths**. Existing betting-history overhead and historical
approximately 95% evaluator profiling bottleneck remain documented; the historical
profile must not be assumed to describe every new workload. **Full strategic decision
latency is unestablished.** No performance optimization occurred during publication.

## Limits and proposed next work

Heads-up-only executable simulation; no multiway betting or mutable external
bankroll application. Callers own hand/branch uniqueness. Replay requires compatible
deterministic evaluator semantics; cached audits do not replace actual replay.
Command/event/JSON budgets bound accepted records (1,024 commands, 8,192 events,
4 MiB JSON, depth 48, 100,000 value nodes), not absolute runtime or process RSS.
Large-tree behavior, retained-state growth and sustained concurrency remain
unvalidated. Project license is undecided. Existing Node.js action deprecation
warnings are nonblocking; action upgrades were outside this publication scope.
No trained strategy, strategic strength, CFR, self-play training, interface or API.

[V0.3E planning checklist](roadmap.md#v03e-proposed-readiness-checklist--planning-only)
requires separately authorized trusted internal execution investigation without
weakening external validation, independent equivalence across transitions and
observations, workload-specific evaluator profiling, legitimate perfect-recall
information-set contracts distinct from operational IDs, and bounded tree/history/
concurrency/RSS/replay/randomness experiments. It must set workload-specific targets,
memory limits, correctness criteria and unresolved blockers before consolidated
V0.3.0. No V0.3E or V0.4 implementation is authorized here.

## Permanent publication record

[Implementation PR #15](https://github.com/MichelHabre/Poker-Pro-AI/pull/15), approved
head **7c69a04b04b91b4ebb0f0f5f3f6082b478bb34c7**, merged as
**57d0553a5d64728fa279fcdabf2027f54e9f1915**, preserves all five implementation
commits. Separate release preparation changes metadata/documentation only.
The [official GitHub prerelease](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.3.0-alpha.4)
records the release-preparation PR/head/merge, final validated commit, main and tag CI
and annotated tag object after those steps complete. All eight previous tags,
commits, PRs, fixtures, validation reports and raw artifacts remain unchanged.
