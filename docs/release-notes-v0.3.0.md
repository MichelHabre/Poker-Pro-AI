# v0.3.0 — Poker Simulation Engine

Approved official **regular release**, Python package **0.3.0**, consolidating V0.2
mathematics and all five V0.3 prereleases. Owner final technical/publication approval
covers PR #19 approved head46107b8, merged as365782c with four commits preserved.
Separate validated preparation changes current metadata/config/docs only.
This pre-1.0 research release is **not production certification**, professional-level
strategy or completed AI. No registry publication, new dependency or license selection.

## Integrated capabilities

- Retained V0.2 mathematics:52 physical cards, deterministic decks,1,326 starting
  combinations/169 classes, five/seven-card evaluation through optional PokerKit,
  exact combinatorics/hypergeometric/runouts, static weighted ranges, joint disjoint
  conditioning, exact/Monte Carlo one-common-pot fractional shares and uncertainty,
  exact EV/variance/pot odds/explicit terminal assumptions and source-preserving valuation.
- **V0.3A**: immutable library-neutral configurations, game/action/state/observation
  contracts and formal nlhe-cash-v1; independently investigated simulator feasibility.
- **V0.3B**: PP-owned heads-up betting, legal integer bounds, short/full raise rights,
  reopening/response obligations, immutable atomic transitions and unmatched returns.
- **V0.3C**: general2–9-player contribution layers/refunds/eligibility, actual-evaluator
  per-pot winners, folded dead money, exact integer payouts, ties/clockwise distinct
  odd chips, separate absolute final balances, refund reconciliation and selected exposures. This general math does not execute multiway betting.
- **V0.3D**: complete exactly-two-seat hands, explicit/private-seeded dealing,
  automatic streets/burns/all-in runouts, full-hand refund reconciliation, immutable
  forks/state-bound requests, selected observations/fixed safe errors, public versus
  privileged event separation and deterministic versioned JSON replay with actual
  compatible-evaluator evidence verification.
- **V0.3E**: audited HandEngine reference plus engine-owned immutable trusted execution
  reusing authoritative mechanics and all betting/card/chip/settlement checks; actual
  final-only replay alongside retained all-state replay; exact DecisionInformation1
  with conditional recall assumptions, operational independence/hidden-data exclusion.

No new production algorithm, rule, evaluator, dependency or optimization in consolidation.
No unrestricted public validation bypass/global trust registry/unbounded cache.

## Consolidation validation

**838 normal tests**: all822 retained and16 focused end-to-end integration cases;
CPython3.11.18/3.12.16/3.13.18 local passes. Exhaustive3.12: **2,598,960 five-card
hands /7,462 fully ordered values**. Strict typing **30 production modules /22
scripts**. Independent mathematical, physical/cashflow/rank/per-chip references retained.

New scenarios connect selected observations/information to explicit privileged fixed-
opponent analysis, common-pot equity/terminal EV, real actions/settlement/balances and
actual audited/trusted replay. They distinguish sunk chips, unmatched-overbet returns
and fractional board ties. Both buttons/default/unequal stacks and private-seeded
versus explicit initialization are covered. Existing full suite retains folds at
each street, short/all-in/refund/sibling/error/hidden-information edge cases.

Bounded rerun:1,000 visited states and100 completed randomized hands with exact
state/view/legal/event/refund/ledger/JSON equivalence plus independent references.
The tree includes **816 terminal/actual replay checks**, is a bounded lexicographic
prefix primarily of short-stack roots, with **maximum one accepted action**; it is
not broad long-history coverage. Random rerun: **379 accepted actions**, **1,516
injected rejections**, **105 complete/partial replay checks**. Larger historical
experiments were not rerun during consolidation or publication.
Historical10,000-node/1,000-hand evidence is preserved, not rerun; five historical
frontier nodes remained at the cap. Neither is exhaustive full-game NLHE proof.
Durable alpha.4 synthetic fixtures, canonical serialization, rules/schema/bindings/
events and deterministic best-five semantics remain unchanged. Both fresh installed-
wheel modes pass on3.11–3.13; source archive checks retain fixtures/docs/notices.

## Performance and retained resource evidence

Same M4 Max36GiB/macOS15.7.3 arm64/CPython3.12.16/PokerKit0.7.8, unchanged harness,
200/200-chip stacks, blinds1/2,button0, explicit deck17 for microbenchmarks, actual
evaluation and actor observations in checkdown/sustained. Measurements were made
during consolidation under0.3.0a5; none was rerun or relabeled during publication. Sequential ordinary10warmups/five×30;
long3warmups/five×3; separately sampled percentiles/allocations. Sustained three×300
complete hands includes fresh identity/init, observations/legal choices, actions and
settlement, excludes replay/training. Full methodological boundaries and raw data:
[consolidated validation](validation-v0.3.0.md#bounded-equivalent-workload-performance-regression).

| Workload | Audited | Trusted |
| --- | ---: | ---: |
| Checkdown with observations | 13.956ms | 2.430ms |
| Raise after90 actions | 123.742ms | 2.588ms |
| Sustained complete simulation | 69.68hands/s | 394.90hands/s |
| Initialization | 112.675µs | 113.992µs |
| Actor observation/legal actions | 165.443µs | 45.939µs |
| Ordinary call | 257.368µs | 145.714µs |
| All-in runout | 1.288ms | 0.920ms |
| Actual replay (all-state / final-only retention) | 7.777ms | 1.993ms |

Historical V0.3E targets/evidence remain separately preserved:14.010→2.443ms,
122.713→2.620ms,69.39→393.53hands/s; initialization **3.50% regression**.
No material implementation regression found; unchanged production/harness bytes and
small local timing differences do not prove statistical equivalence or universal latency.
Audited replay retains every stable state; trusted replay retains the final state
only. Both perform actual evaluator reconstruction/full evidence comparison, but
output retention/allocation contracts differ. Simulation rates are not
AI training throughput or full strategic decision latency.

Retained10,000-state resources:~8.023MB incremental traced allocations/~63.947MB RSS.
Reviewed sampled whole-process-family RSS<252MB against4GiB experiment ceiling;
selected-PID peak sums are not whole-family upper bounds. Retain corrected methodology,
pilot/pre-review qualifications and bounded single/2/4-thread/process reconciliation
with one intentional isolated failure per workload. No new concurrency stress claim.

## Limits and next approval gates

Exactly two-seat execution; independent2–9-player settlement math; history-dependent
validation/hash/tuple costs; compatible deterministic evaluator; caller identity and
metadata obligations; supported-interface trust, not hostile-Python sandbox security;
replay consistency, not cryptographic authentication; bounded resources/limited
concurrency; no mutable external bankroll. Project license remains undecided.
Node.js Actions warnings remain nonblocking. No demonstrated strategy/GTO/trained
intelligence or full strategic decision latency. Terminal mathematical models retain
explicit assumptions and unmeasured behavioral/model uncertainty.

No new optimization was implemented during consolidation or publication.

Readiness remains **LIMITED** for small formally specified game preparation and bounded
heads-up NLHE research, **NOT EVALUATED / NOT READY** for large-scale solving/neural
training. After separately approved consolidated publication, proposed **V0.3F Visual
Simulator Playground** requires separate implementation/dependency/hosting/release/
deployment approval; then V0.4 research only under applicable approval. No interface,
API/hosting, strategic policies, CFR, self-play or neural training built here.

[Critical review](review-v0.3.0.md), [validation/raw artifact links](validation-v0.3.0.md),
[architecture](architecture.md), [rules](game-rules-v1.md),
[ADR0008](decisions/0008-trusted-execution.md), [lifecycle](lifecycle-v1.md),
[replay](replay-format-v1.md), [information contract](information-set-v1.md),
[readiness](training-readiness-v0.3e.md), [version inventory](version-alignment-v0.3.0.md),
[checklist](release-v0.3.0-checklist.md), [roadmap](roadmap.md).
## Historical releases and implementation records

All five official prereleases and their original records remain unchanged:

| Submilestone | Official prerelease | Implementation / release preparation |
| --- | --- | --- |
| V0.3A contracts/feasibility | [alpha.1](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.3.0-alpha.1) | [PR9](https://github.com/MichelHabre/Poker-Pro-AI/pull/9) / [PR10](https://github.com/MichelHabre/Poker-Pro-AI/pull/10) |
| V0.3B betting | [alpha.2](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.3.0-alpha.2) | [PR11](https://github.com/MichelHabre/Poker-Pro-AI/pull/11) / [PR12](https://github.com/MichelHabre/Poker-Pro-AI/pull/12) |
| V0.3C settlement | [alpha.3](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.3.0-alpha.3) | [PR13](https://github.com/MichelHabre/Poker-Pro-AI/pull/13) / [PR14](https://github.com/MichelHabre/Poker-Pro-AI/pull/14) |
| V0.3D lifecycle/replay | [alpha.4](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.3.0-alpha.4) | [PR15](https://github.com/MichelHabre/Poker-Pro-AI/pull/15) / [PR16](https://github.com/MichelHabre/Poker-Pro-AI/pull/16) |
| V0.3E optimization/readiness | [alpha.5](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.3.0-alpha.5) | [PR17](https://github.com/MichelHabre/Poker-Pro-AI/pull/17) / [PR18](https://github.com/MichelHabre/Poker-Pro-AI/pull/18) |

[V0.2 mathematical release](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.2.0),
[consolidation PR19](https://github.com/MichelHabre/Poker-Pro-AI/pull/19),
[approved branch CI](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/48366788339),
[approved PR CI](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/48366802891).

Prior architectural decisions: [ADR1 evaluator](decisions/0001-pokerkit.md),
[ADR2 equity](decisions/0002-showdown-equity.md), [ADR3 EV](decisions/0003-decision-mathematics.md),
[ADR4 feasibility](decisions/0004-simulator-feasibility.md), [ADR5 betting](decisions/0005-betting-engine.md),
[ADR6 settlement](decisions/0006-settlement-accounting.md), [ADR7 lifecycle/replay](decisions/0007-full-hand-replay.md),
[ADR8 trusted execution](decisions/0008-trusted-execution.md).
[Historical A validation](validation-v0.3a.md), [B validation](validation-v0.3b.md),
[C validation](validation-v0.3c.md), [D validation](validation-v0.3d.md),
[E validation](validation-v0.3e.md), [consolidation validation](validation-v0.3.0.md).
Raw [audited workloads](benchmarks/v0.3.0-audited-workloads.json),
[trusted workloads](benchmarks/v0.3.0-trusted-workloads.json),
[tree](benchmarks/v0.3.0-tree-validation.json), [random](benchmarks/v0.3.0-random-validation.json),
[historical memory](benchmarks/v0.3e-memory-resources.json),
[reviewed concurrency](benchmarks/v0.3e-concurrency-reviewed.json),
[baseline profile](benchmarks/v0.3e-baseline-profiles.json),
[optimized profile](benchmarks/v0.3e-optimized-profiles.json).

## Publication and next gate

[Release-preparation validation](release-validation-v0.3.0.md) records actual0.3.0
metadata/wheel/source checks and preservation. The
[official regular GitHub release](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.3.0)
records post-commit preparation PR/head/merge, final validated main, annotated tag
object/target and exact final-main/tag CI links/results. These cannot be inferred
from the earlier approved-head checks. All ten historical annotated tags and nine
existing release records remain intact, along with commits, PRs, reports, fixtures,
references and raw artifacts. V0.1 stays a tag without an unrelated retroactive release.

V0.3F Visual Simulator Playground is the **next separately gated milestone**. Proposed
browser-accessible graphical HU table: play against scripted demonstration opponents,
spectate simulated hands, inspect engine calculations/events and navigate replay.
All chips are simulated; visible cards/stacks/pots/board and engine-generated legal
controls remain authoritative Python-engine outputs. Separate player-visible and
privileged research modes. No duplicated rules or misleading trained-AI claims.
Potential zero-cost deployment is an objective, not a hosting decision. Actual scope,
stack/web dependencies/API, release numbering, provider and deployment need separate
approval. None is selected/implemented/deployed here. V0.4/0.5/0.6 roadmap scopes remain.

**Total paid-service expenditure: $0.** Stop after publication; no V0.3F or V0.4 begun.
