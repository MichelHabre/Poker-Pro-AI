# v0.3.0-alpha.2 — Betting Mechanics

Approved V0.3B prerelease, Python package **0.3.0a2**, Python **3.11–3.13**.
[Implementation PR #11](https://github.com/MichelHabre/Poker-Pro-AI/pull/11) at
approved head cd73c49f556883e436f5dc6b413ed19c255b7ca1 merged with history preserved
as acf2e33b3ba6f72bcca79bb8a1aeffc90dbfa589. All five incremental commits remain.
The separate release-preparation PR aligns metadata, CI smoke and documentation;
the [official release record](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.3.0-alpha.2)
provides its identifiers, final validated commit and final-main/tag CI links.

## Implemented scope and approved architecture

- PP-owned immutable **heads-up, per-street** betting engine; exactly two occupied
  seats execute. Explicit full-deck initialization, clockwise heads-up dealing,
  blind posting and short-stack blind handling; no ambient RNG in betting core.
- Exact compact legal-action bounds: incremental call/bet amounts, total-to raises,
  full and short wagers, capped calls, per-player reopening rights, pending response
  obligations and the big-blind option. No meaningless raise against an all-in player.
- Atomic invalid-action rejection with immutable state branching. Closed rounds,
  explicit unmatched-contribution refunds and terminal-awaiting-settlement states;
  refunds are not winnings. Integer chip conservation and action-time all-in history.
- Hidden-information isolation through selected public fields and own cards;
  deterministic per-street action replay and audited origin-based transitions.

[ADR 0005](decisions/0005-betting-engine.md) is owner-approved: PP owns rules,
legal-action generation, transitions, accounting and observations because a clean
supported PokerKit simulator adapter satisfying PP rules and private RNG requirements
was not established in the bounded investigation. The existing optional PokerKit
hand evaluator is unchanged; full-simulator comparisons remain research-only.
Preserve [ADR 0004](decisions/0004-simulator-feasibility.md) and its findings.
Rules remain **nlhe-cash-v1**. Schema-2 betting state composes unchanged schema-1
physical snapshots. Imported postflop origins remain trusted for prior hand/deal
provenance; this is not full historical reachability validation. Multiway scalar
fixtures and 2–9-seat configuration contracts do not constitute multiway execution.

## Validation

**529 normal tests**; retained slow exhaustive validation checks **2,598,960 five-card
hands**, category/full-key agreement and the complete ordering of **7,462 comparison
values**. Earlier independent sampled seven-card, equity and EV validation remains.
Strict mypy covers **22 production modules and 11 scripts**. CI validates normals,
strict typing and installed core-only wheels on Python 3.11, 3.12 and 3.13; the slow
exhaustive test runs on 3.12. Local release validation additionally exercises the
optional-PokerKit installed wheel. Mandatory runtime dependencies remain empty.

Release-preparation local checks on CPython 3.12.16: **529 passed, 1 deselected
in 10.32 s**; slow exhaustive **1 passed, 529 deselected in 23.82 s**. Strict mypy
passed (22 production modules/11 scripts), pip check passed, and isolated core-only
and optional-PokerKit installed-wheel smoke passed at 0.3.0a2. Editable installed
metadata also verified 0.3.0a2. The initial optional smoke invocation omitted the
required `--evaluation` flag and correctly rejected the populated environment;
rerunning with that flag passed without source changes.

The [technical validation report](validation-v0.3b.md) preserves implementation-time
results and methodology. Release metadata does not rerun or relabel old benchmarks.
[Approved branch CI](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/48125221808)
and [approved PR CI](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/48125432011)
passed all six jobs. [Implementation merged-main CI](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/48141008220)
validates the history-preserving merge. Final publication CI is recorded in the release.

Independent reference ledger imports neither production betting nor PokerKit;
hand-derived reopening fixtures and a separate heads-up closure criterion avoid
validating only the production queue. Eight PokerKit differential agreement cases
cover both button positions and four compatible preflop sequences; known provider
rule disagreements remain explicit rather than silently changing PP conventions.

[Bounded search artifact](benchmarks/v0.3b-bounded-validation.json): 150 small-stack
configurations, 300 preflop/prepared-flop roots, **1,448 nodes, 1,148 accepted edges,
12,234 rejections, 994 closed leaves**, maximum depth 4. Every positive priced amount
through total supply + 1 is checked at each node. Independent accounting/closure,
conservation, atomic rejection and immutable sibling checks pass. Seeds 0–19 cover
**200 randomized roots, 382 accepted edges**, maximum depth 6, stacks 2–100. CI uses
the smaller stack-1–3 search plus the same randomized property test. These are bounded
heads-up street results, not exhaustive NLHE or a full simulation tree. Twelve pure
threaded calls agree; sustained concurrency suitability remains unmeasured.

## Historical measured workloads and memory

[Raw benchmark artifact](benchmarks/v0.3b-macos-python312.json), Apple M4 Max,
36 GiB, macOS 15.7.3 arm64, CPython 3.12.16. Deck seed 20261208, stacks 200 each,
blinds 1/2; 20 warmups, five batches of 300 operations, median batch means, default
GC and discarded results. Prepared states/deck excluded except initialization and
sequence workloads; request/result construction and **normal validation are included**.
Separate 50 single-operation tracemalloc peak samples; not RSS. Raw source revision,
per-file hashes and implementation-time metadata remain unchanged.

| Operation | Median µs/op | Separate traced peak bytes |
| --- | ---: | ---: |
| Explicit-deck initialization | 68.573 | 5,368 |
| Initial legal actions | 24.014 | 3,336 |
| Valid call | 80.034 | 5,008 |
| Invalid call rejection | 25.242 | 3,376 |
| Big-blind check closes round | 97.400 | 5,072 |
| Fold and unmatched return | 107.386 | 5,376 |
| Observation after raise | 49.171 | 3,472 |
| Two immutable sibling branches | 165.877 | 6,000 |
| Initialization plus four actions | 525.217 | 7,952 |
| Branch after 50 historical actions | 951.253 | 5,512 |
| Branch after 90 historical actions | 1,638.644 | 5,832 |

Current-street auditing is **O(history length) per call**; repeated long-path auditing
can require **quadratic total work**. A branch at 90 actions measured approximately
**1.639 ms**. Retaining 100 siblings traced **79,240–119,416 bytes** incremental Python
allocations (approximately **79.2–119.4 kB**), excluding existing parent storage;
83,248–123,472 bytes peak. These are **not RSS or large-scale training-throughput
results**. No cold-start, latency percentiles, sustained load or fair PokerKit speed
ratio is established. The historical approximately **95% hand-evaluator profiling
bottleneck** remains an earlier equity measurement. **Full decision latency is
unestablished**; no strategic decision pipeline exists.

## Limitations and next gates

Heads-up execution only; trusted imported postflop origins; no complete production
side-pot settlement or final payout ledger; no complete automatic street progression,
hand/deal/system-event replay or serialization; no executable multiway simulation.
Refund provenance is per-street, not a complete system ledger. Sustained training
throughput and concurrency suitability remain unmeasured; history-dependent branching
is a scaling limitation. No trained strategy, strategic strength or training readiness
is claimed. Project license remains undecided; existing nonblocking Node.js action
deprecation warnings remain. No unrelated production changes or optimizations were
introduced in release preparation.

[Future candidates](future-optimizations.md): incremental betting validation, explicit
trusted internal transition boundaries, structurally shared/persistent histories,
correctness-preserving redundant-check reduction, repeated branching and large-tree
memory measurements. Evaluate necessity during separately approved V0.3E; none is
implemented now. [Roadmap](roadmap.md) proposes V0.3C contribution-layer pots,
eligibility, unmatched-return reconciliation, HandEvaluator winner selection,
multiple-odd-chip splitting and a conserved final settlement ledger. General multiway
settlement fixtures would not imply multiway betting. **Do not begin V0.3C without
separate approval.**

All historical commits, PRs, published versions/tags, reports, mathematical references,
ADRs and raw artifacts remain preserved. No PyPI publication. Total paid-service
expenditure: **$0**.
