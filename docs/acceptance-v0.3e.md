# V0.3E acceptance and bounded experiment plan

Status: authorized investigation; not a release or training authorization. Base
82d27f233b4ddeb0a20dd4a271a29cd97d09db89; Python metadata remains 0.3.0a4.

## Before production changes

Reproduce the unchanged benchmark_full_hand workload on M4 Max/36 GiB; retain
separate new baseline JSON and original historical artifacts. Profile complete
checkdown, observation, full JSON replay and 90-action branching using cProfile:
include cumulative and exclusive costs/call counts for full reconstruction, street
validation, physical validation, hashing, tuples, card/chip checks, observations,
evaluation, settlement and replay materialization. Inclusive costs overlap and
must not be summed. Tuple allocation/copying may be attributed to caller exclusive
costs rather than separately resolvable C functions. Select changes after evidence.

## Budgets (local research, not engine guarantees)

One substantial experiment at a time; no concurrent benchmarks. A single job gets
180 s initially, validation expansion at most 600 s per isolated experiment.
Initial tree/retention maximum10,000 states; randomized target1,000 completed hands.
Aggregate additional experiment memory ceiling4 GiB. Resource harness must check
actual RSS with an explicit bounded workload and stop growth well below ceiling;
parent+2/4-worker child budgets count toward aggregate, record observed peak RSS.
Use at most4 standard-library workers, <=256 hands per worker initial concurrency
batch, <=10,000 tree nodes, <=1,024 commands/8,192 events and existing JSON caps.
Budget failures are explicit experiment failures/partial coverage, never fabricated
terminal outcomes. No arbitrary workload escalation. OS sampling/ru_maxrss are
measurements, not proof of a hard allocator bound; use conservative per-worker
limits and parent supervision. Every artifact records actual bounds/counts/seeds.

## Targets and mandatory correctness gates

Investigation targets, not promises: same checkdown+observations <3 ms; same raise
after90 actions <5 ms; same fresh-ID sustained workload >350 complete hands/s.
Report achieved/missed honestly. Reference and optimized boundaries separately;
no precomputed ranks or omitted observations/audits represented as equivalent work.
Warmups, batch counts, explicit decks/configs, source/hash/runtime/dependencies,
raw timings, batch medians and sampled per-operation p50/p95 recorded. Percentile
sample sizes are bounded; not production tail guarantees. Tracemalloc separate
from timings; current/peak RSS distinguished from traced allocations.

Mandatory: retain720 tests plus new equivalence/trust/info-set/resource regressions;
exhaustive2,598,960 five-card hands and7,462 ordered values; independent seven-card,
cashflow, rule and settlement checks; unchanged durable JSON fixtures across3.11–13;
strict typing and both wheel modes. Equivalence covers every FullHand field, selected
views/legal actions, bindings, errors, card partition/refunds/evaluation/ledger/net
profits, event numbering and canonical replay JSON on identical accepted commands.
Test rejected inputs, evaluator failure, source/sibling preservation and untrusted
construction/replacement. Shared-rule comparison supplements independent references.

## Stop conditions

No incompatible binding/event/replay schema changes without separate approval.
No evaluator representative changes without separate identity. Preserve audited
reference; no unrestricted skip flag. Reject optimization lacking correctness or
measured benefit. Information-set contract must omit operational/hidden data and
preserve full legitimate observation/action recall, not merely current pot/stacks.
Readiness matrix distinguishes small formally specified games, bounded heads-up NLHE
and large-scale solving/training. No CFR/training is implemented to demonstrate it.
PR publication and final-head CI are authorized; merging/tagging/releasing are not.

Baseline completed within180 s. Profile selection is recorded in ADR0008. Preserve
existing per-street/physical validation in the initial candidate; do not silently
weaken it to meet a target. Reevaluate only if necessary and justified by new evidence.
