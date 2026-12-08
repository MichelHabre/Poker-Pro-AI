# v0.3.0-alpha.3 — Pot Construction & Payouts

Approved V0.3C prerelease, Python package **0.3.0a3**, Python **3.11–3.13**.
[Implementation PR #13](https://github.com/MichelHabre/Poker-Pro-AI/pull/13), approved
head 35ea33620eace5fa1850cc72597a3f9b45ff715e, merged with history preserved as
9a48ffd9ac346b55b1cf5955e05ee6e17ecd6cce. All six incremental commits remain.
A separate validated release-preparation PR aligns metadata, installed assertions,
both CI wheel modes and documentation. The
[official release record](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.3.0-alpha.3)
retains its identifiers, final validated release commit and final-main/tag CI links.

## Implemented and approved architecture

- Immutable library-neutral settlement contracts with explicit chip-unit labels;
  general **2–9-player** contribution-layer mathematics, main/side pots, folded
  dead-money accounting, independent eligibility and unmatched contribution refunds.
- PP owns layers, eligibility, refunds, winner determination and integer payouts.
  The existing **HandEvaluator** protocol remains the evaluation boundary; evaluate
  each required hand once per settlement. PokerKit remains optional for evaluation
  and research comparisons, not a complete production simulator.
- Exact quotient/remainder split pots: one odd chip per distinct tied eligible
  winner clockwise **strictly after the button**, restarting independently per pot.
  Preserve ADR 0004's expected [9,9,11,11,10] multiple-odd-chip fixture.
- Separate absolute final-balance ledgers and net hand profit/loss; exact integer
  conservation. Old refunds are provenance already reflected in remaining stacks,
  never credited twice or reconstructed into new escrow.
- Terminal-only integration with the exactly two-seat PP betting engine. Reject
  premature requests; distinguish last-player fold and completed-river showdown.
  Schema-1 settlement composes game schema 1 and betting schema 2 without changing
  their pre-settlement invariants. Rules remain **nlhe-cash-v1**.
- Pure immutable repeated calculation produces identical absolute balances. The
  distinct settled lifecycle type is rejected as input; there is no additive
  payout application command. This prevents duplicate payout at the current boundary,
  not an unimplemented external-bankroll transaction system.
- Public payout projections expose winning hands and legitimately exposed prior
  hands only. Fold termination reveals no additional cards and requires no evaluation.
  Other private hands, deck/burns/seeds and privileged evaluator data remain excluded.

[ADR 0006](decisions/0006-settlement-accounting.md) is owner-approved. Preserve
[ADR 0004](decisions/0004-simulator-feasibility.md),
[ADR 0005](decisions/0005-betting-engine.md) and all provider-mismatch evidence.
Imported postflop origins remain trusted; complete hand identity and cross-street
refund provenance remain future orchestration requirements. General settlement
accounting does not establish executable multiway betting or full legal reachability.

## Validation

**619 normal tests**, retaining all 529 earlier tests; retained exhaustive validation
of **2,598,960 five-card hands and 7,462 ordered comparison values**. Strict mypy
covers **25 production modules and 13 scripts**. Python **3.11, 3.12 and 3.13** CI
runs normal tests, strict typing and both core-only and optional-PokerKit installed
wheel validation; slow exhaustive validation runs on 3.12. Mandatory dependencies
remain empty. Installed package metadata is 0.3.0a3.

[Implementation branch CI](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/48149560676)
and [implementation PR CI](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/48149570091)
passed all six final-head jobs. [Technical validation/review](validation-v0.3c.md)
preserves implementation-time evidence, exact derivations, fixtures, commands,
coverage limits and raw source fingerprints; publication does not relabel historical
benchmark results.

[Independent bounded artifact](benchmarks/v0.3c-bounded-validation.json):
- A separate unit-height/per-chip reference imports no PP or PokerKit helpers;
  production uses distinct caps and quotient/remainder allocation.
- **11,136 bounded settlement cases**: 2/3 players, contributions 0..3, all non-all-
  folded masks, binary rankings and buttons; **10,128 valid reference comparisons**,
  **1,008 invalid-eligibility rejections**. Each valid case also checks rotation and
  identity relabeling, layers, refunds, awards and exact conservation.
- **500 seeded cases**, private seeds 0..19, 25 each, 2–9 players, contributions0..30:
  461 valid, 39 rejected. Global RNG remains unchanged.
- Reachable heads-up preflop coverage: **32 configurations, 132 nodes, 100 edges,
  42 terminal-fold settlements**, explicit100,000-node budget. Prepared-river
  integration is tested separately, including an already-normalized100-chip return;
  no complete automatic runout or multiway execution is claimed.
- Hand-derived fixtures include50/100/200 -> main150/side100/refund100 with different
  winners, ties, folded dead money, strongest hand ineligible for a side pot, multiple
  odd chips, zero/max chip boundaries, malformed evaluator contracts and privacy.
- Review corrected missing standalone chip-unit labels with six regressions and
  strengthened public financial/exposure contract guards. No prior production
  algorithm changed. Review evidence and oracle validation are distinct from
  external certification.

Release-preparation local CPython3.12.16 validation: **619 passed, 1 deselected in
10.60s**; slow exhaustive **1 passed, 619 deselected in24.42s**. Strict mypy passed
25 production modules/13 scripts, dependency consistency passed, and isolated
core-only/optional-PokerKit wheel smoke passed at **0.3.0a3**. Editable metadata
also verifies0.3.0a3. Production and raw evidence fingerprints remain unchanged.

## Historical performance and memory methodology

[Raw final-source artifact](benchmarks/v0.3c-macos-python312.json): Apple M4 Max,
36GiB, macOS15.7.3 arm64, CPython3.12.16, PokerKit0.7.8;200 starting chips per player,
HU contributions100/100, three levels50/100/150, nine levels10..90. Explicit board
2c3d7h9sTc; odd-chip fixture AsKsQsJsTs; integration fold deck seed17.

20 warmups, five300-operation batches, median batch means and reciprocal throughput.
Normal validation/output construction included; prepared inputs/imports/precomputed
actual values excluded. Precomputed workloads look up actual HandEvaluator results;
actual workloads invoke it per required player. Separate50-operation tracemalloc
peaks and100 retained results. Single process/default GC/discarded timing outputs;
not cold-start/percentile/concurrent/full-simulator or training-throughput evidence.

| Workload | Median µs/op |
| --- | ---: |
| HU contribution-layer construction | 6.727 |
| Three / nine contribution levels | 15.837 / 58.297 |
| Fold settlement without evaluation | 21.308 |
| HU showdown precomputed / actual | 34.694 / 213.095 |
| Nine-player showdown accounting precomputed / actual | 242.495 / 1,081.549 |
| Multiple tied winners / odd chips, precomputed | 50.696 |
| Settlement-result validation | 11.258 |
| Two identical immutable calculations | 68.785 |
| Public projection | 26.273 |
| Terminal-fold integration | 123.491 |
| Prepared-river integration precomputed / actual | 155.320 / 339.551 |
| Terminal betting history audit alone | 37.756 |

Retaining100 results traced **92,416 bytes incremental /95,992 peak**, excluding
prepared inputs. Traced Python allocations are **not RSS or measured training memory
requirements**. Do not subtract independently timed medians as a profiling estimate.
Historical approximately **95% evaluator bottleneck** and **O(history)** betting audit
remain, with potentially quadratic total work on repeated long paths. Full decision
latency, complete simulator throughput, sustained training readiness and large-tree
memory/concurrency suitability remain unestablished. Preserve
[V0.3E optimization candidates](future-optimizations.md); no optimization is implemented.

## Limitations and planning gates

Heads-up-only executable betting; trusted postflop origins and incomplete earlier-
street refunds; no automatic streets or complete hand/deal/system-event replay;
no unique-hand application ledger for mutable external bankrolls; no executable
multiway betting, trained strategy or established strategic performance. Project
license remains undecided; existing nonblocking Node.js action warnings remain.

[Proposed V0.3D requirements](roadmap.md#proposed-v03d-requirements--planning-only)
cover complete immutable hand lifecycle, explicit burns/board consumption, automatic
all-in runouts and terminal settlement, unique identities, complete cross-street
refunds, public/privileged histories, deterministic explicit-deck/event replay,
private RNG ownership, normal execution without trusted imported origins, immutable
branching and correct observations. Public refund-completeness indication and
sanitized policy error records are future requirements. Current privileged settlement
suppresses displayed evaluator exception chaining, but Python internal context can
remain; never pass raw privileged exceptions/chains to policies. **Planning only:
do not implement V0.3D during publication.**

All historical tags, commits, PRs, ADRs, reports, references and raw artifacts remain
preserved. No PyPI publication, algorithm changes or unrelated production work.
Total paid-service expenditure: **$0**.
