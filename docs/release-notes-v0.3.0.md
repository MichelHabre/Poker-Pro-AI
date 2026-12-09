# V0.3.0 — Poker Simulation Engine (candidate summary)

**Draft for consolidation review, not a published release.** Current installed
package stays0.3.0a5; v0.3.0/Python0.3.0 regular release requires separate final
technical/publication approval and validated release preparation. Pre-1.0 research
consolidation is not production certification or completed strategic poker AI.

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
  per-pot winners, ties/clockwise distinct odd chips, final absolute balances and
  selected exposures. This general math does not execute multiway betting.
- **V0.3D**: complete exactly-two-seat hands, explicit/private-seeded dealing,
  automatic streets/burns/all-in runouts, full-hand refund reconciliation, immutable
  forks/bindings, safe observations/errors and privileged deterministic replay.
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
Historical10,000-node/1,000-hand evidence is preserved, not rerun; five historical
frontier nodes remained at the cap. Neither is exhaustive full-game NLHE proof.
Durable alpha.4 synthetic fixtures, canonical serialization, rules/schema/bindings/
events and deterministic best-five semantics remain unchanged. Both fresh installed-
wheel modes pass on3.11–3.13; source archive checks retain fixtures/docs/notices.

## Performance and retained resource evidence

Same M4 Max36GiB/macOS15.7.3 arm64/CPython3.12.16/PokerKit0.7.8, unchanged harness,
explicit decks/configuration, actual evaluation. Sequential ordinary10warmups/five×30;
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

Historical V0.3E targets/evidence remain separately preserved:14.010→2.443ms,
122.713→2.620ms,69.39→393.53hands/s; initialization **3.50% regression**.
No material implementation regression found; unchanged production/harness bytes and
small local timing differences do not prove statistical equivalence or universal latency.
Actual replay contracts retain different amounts of output. Simulation rates are not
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
Implementation PR/head and verified final-head CI links are recorded in the PR;
final publication record does not exist yet. Preserve all ten historical annotated
tags and all existing releases, commits, PRs, reports, fixtures/references and raw artifacts.
**Total paid-service expenditure: $0.** No package-registry publication.
