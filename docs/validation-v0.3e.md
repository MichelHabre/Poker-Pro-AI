# V0.3E — Simulator Optimization, Independent Validation & Training Readiness

Status: authorized implementation candidate, local validation and PR publication;
not merged/released. Base alpha.4 **82d27f233b4ddeb0a20dd4a271a29cd97d09db89**.
Branch feature/v0.3e-simulator-readiness. Package stays **0.3.0a4**. Proposed after
final approval: v0.3.0-alpha.5 / Python0.3.0a5. No V0.3.0 consolidation, V0.3F or
V0.4 implementation/publication. Paid-service expenditure **$0**.

## Pre-optimization specification and measured selection

[Acceptance criteria and budgets](acceptance-v0.3e.md) and
[ADR0008](decisions/0008-trusted-execution.md) precede production changes.
AGENTS, README/changelog, architecture, roadmap, rules, ADRs0001–0007, lifecycle,
replay and historical validation/optimization records were reviewed. Main was clean
and matched origin/main at alpha.4; nine annotated historical tags were recorded.

Unchanged V0.3D harness reproduced on Apple M4 Max36GiB, macOS15.7.3 arm64,
CPython3.12.16/PokerKit0.7.8: initialization106.922µs, complete checkdown14.384ms,
90-action raise123.944ms, corresponding audit121.616ms, sustained69.03hands/s.
[Reproduced baseline](benchmarks/v0.3e-reproduced-baseline.json) is separate from
unchanged [historical V0.3D evidence](validation-v0.3d.md).

[Baseline profiles](benchmarks/v0.3e-baseline-profiles.json) attribute ~95% inclusive
checkdown cost to full-hand audit, nested street validation~61%, physical snapshot
validation~48%, actual evaluator~1.8%; replay audit~81%. These costs overlap. Call
counts/exclusive times are retained; recursive cumulative attribution can exceed100%
and is not an additive decomposition. Snapshot validators include card/chip/history
checks; tuple copies/allocations appear in caller exclusive cost and separate traces,
not an independently separable precise timing. Hashing, observation, evaluation,
settlement, JSON decoding and record materialization are individually identified.
Do not transplant the historical ~95% evaluator profile into these workloads.

## Selected architecture and production changes

**TrustedHandEngine** issues opaque immutable **TrustedHand** capabilities only after
its own initialization or actual compatible replay. No public constructor/adoption of
an arbitrary FullHand; dataclass replacement, untrusted records and foreign-engine
handles do not acquire trusted privileges. No global registry/counter/unbounded cache.
Handles expose privileged immutable snapshots for inspection/export, never policies.
Private introspection/object mutation/malicious injected Python code are not sandboxed.
No capability pickling; independent process workers reconstruct explicit inputs.

The optimized path reuses existing **_take** orchestration: no competing rule engine.
It inherits full-hand reachability from the engine-issued parent instead of replaying
the whole prefix before every action/observation. All existing BettingState street
replay validation, physical52-card partition checks, chip invariants, legal bounds,
refund reconciliation, FullHand constructors and settlement checks **remain enabled**.
No public skip_validation. All accepted commands/events/revisions/binding digest bytes
and evaluator best-five representatives remain compatible. Atomic failures publish no
new state. Siblings remain immutable. State bindings are not authentication.

The audited **HandEngine** remains the reference and arbitrary-FullHand boundary.
Two private code extractions share the unchanged selected observation projection
(_observe_produced) and bounded JSON decoder (_parse_replay). Its audit still uses
cached evaluation evidence for structural/provenance proof, not semantic reevaluation.

**verify_replay/load_replay** perform actual compatible evaluation, reconstruct all
accepted commands/system evidence and compare the complete ReplayRecord, returning
only the final trusted state. The existing audited replay API still returns every
stable state. Final-only memory retention is explicitly a different output contract;
replay speed comparisons do not imply identical output-allocation work. Partial
replay requires explicit opt-in, malformed/version/evaluator/budget errors remain
fixed values, canonical JSON and every existing resource cap remain unchanged.
Metadata is caller-attested; consistency is not cryptographic authentication.

**DecisionInformation version1** consumes only selected acting-player observations.
It keeps own observed cards, public board/positions/initial parameters, stack and
contribution context, exact legal bounds and the full ordered betting sequence.
Operational hand/branch IDs, revision/hash/source/runtime/seed and hidden cards are
excluded. Full histories distinguish states with equal current finances.
[Exact information-set contract and conditional perfect-recall argument](information-set-v1.md)
are preparation only: no abstraction, strategy, policy or CFR.

## Rejected/deferred candidates

No evaluator optimization: actual evaluation is ~1.8% of baseline checkdown profile
(~10.5% after removing redundant orchestration audits), not historical95%. Existing
PokerKit adapter/identity/conversions and deterministic representative selection remain
unchanged. Faster backends, native code, dependencies or altered identities add
unjustified maintenance/compatibility risk for these achieved targets.

No incremental betting validator, structural-sharing schema or incremental digest:
the narrow capability path meets all three proposed targets while preserving every
existing validator. Betting histories and hash/tuple scans still cost O(n) per
transition; repeated long paths/replay can remain quadratic. The audited reference
retains potentially quadratic per-call/cubic-path costs. No arbitrary speedup,
large-scale readiness or full strategic decision latency is claimed.

## Independent validation and compatibility

Retain **all720 original normal cases**; final local suite **822 normal tests**
(102 new), **1 exhaustive test**, strict mypy **30 production modules/22 scripts**
and dependency checks. Local normal suite:822 passed/1 deselected in22.22s; slow
exhaustive:1 passed/822 deselected in24.29s. Both installed-wheel modes at0.3.0a4
and source-archive fixture/evidence inclusion passed. Final-head remote CI results are added to the PR after runs
complete; supported Python3.11–3.13, both installed-wheel modes and unchanged durable
cross-runtime fixtures are mandatory. No version bump is made on this feature branch.

Exhaustive five-card validation retains **2,598,960 hands /7,462 fully ordered values**.
The unchanged independent seven-card reference, primitive full-hand card/cashflow
oracle and unit-height settlement oracle supplement shared-rule equivalence. Comparing
two callers of the same defective rule would not alone establish correctness.

New cases cover both buttons, short/unequal/100BB stacks, passive/max/fold schedules,
long histories0/2/10/30/60/90, actual all-in runouts on each street/both buttons, immutable siblings, illegal amounts/wrong hand/stale/
wrong actor/wrong sibling, evaluator failure and sanitized errors, private seeded
reproducibility, unsupported types and modified state rejection, capability construction/
replacement/pickle/foreign ownership, JSON malformed/deep/node/integer/version guards,
unchanged alpha.4 synthetic fixtures, actual/partial replay, operational/hidden-info
key equivalence and remembered-history differences. Small deterministic harness and
thread subsets run in normal CI; large local experiments are not added to CI.

[Bounded tree](benchmarks/v0.3e-tree-validation.json): **10,000 visited nodes**,
8,922 generated edges,1,083 roots started/1,082 configurations completely explored,
5 frontier nodes at stop;6,401 terminal hands (3,595 folds/2,806 showdowns),6,401
complete replay comparisons and14,396 injected rejections. Stack/button/deck domain
is visited in recorded lexicographic order until cap; not every proposed domain
combination is completed and no full-game exhaustive claim is made.

[Randomized validation](benchmarks/v0.3e-random-validation.json): private schedule
seed2026120903; **1,000 attempted/1,000 completed hands**,3,869 accepted actions,
15,476 injected rejections,993 wrong-sibling rejections,1,050 complete/partial replay
comparisons,709 folds/291 showdowns, maximum11 actions (cap64). Decision-street counts
1,855/989/647/378. Every5th hand uses100BB; others1..300 chips, alternating buttons,
private-seeded explicit decks and declared passive/max/fold-at-street/random schedules.

At each accepted boundary compare every FullHand field, bindings, legal/player/public
views, physical partition, chips/refunds, terminal/evaluation/exposure/ledger/profits
and replay records; compare safe rejection codes and unchanged sources on failure.
Terminal/prefix roundtrips compare complete canonical JSON and actual evaluator
reconstruction. Direct mathematical references independently check cards, spending,
rank values and per-chip settlement. No executable multiway betting was introduced.

## Equivalent workload benchmark methodology

[Audited workload data](benchmarks/v0.3e-audited-workloads.json),
[trusted workload data](benchmarks/v0.3e-trusted-workloads.json),
[optimized profiles](benchmarks/v0.3e-optimized-profiles.json).
Same machine/software, stacks200/200, blinds1/2, button0, prepared explicit deck17.
Actual evaluator always invoked. Prepared roots/decks excluded except initialization;
checkdown includes actor observations/legal choice plus8 actions; prescribed betting
sequence has8 actions without observation queries. Both paths include identical
wrapper/binding bookkeeping. Sustained run includes fresh caller IDs/metadata/init,
observations, all actions, actual evaluation and settlement,32 prepared deck seeds.
Reference reconstructs provenance each call; trusted inherits verified parent provenance
and still runs existing rule/physical checks. These boundaries are reported separately.

Ordinary10 warmups, five30-operation batches; long-history3 warmups, five3-operation
batches. Median batch means, default GC, single process/discarded outputs. Separate
31 ordinary/11 long-history per-operation samples provide median/nearest-rank p95;
small samples are not production tail-latency guarantees. Tracemalloc is separate
(10/3 operations), not RSS. Sustained3 batches of300 hands,10 warmups. Imports and
prepared input construction are excluded except explicitly named initialization.
Each artifact records source HEAD, dirty/untracked status and per-file SHA256; labels
are not claims of a clean committed measurement tree. Later commits retain those
exact measured code versions. All old benchmark files are unchanged.

| Equivalent workload | Audited µs | Trusted µs | Speedup | Latency reduction | Trusted sampled p95 µs |
| --- | ---: | ---: | ---: | ---: | ---: |
| `initialize_explicit_deck` | 109.267 | 113.086 | 0.97× | -3.50% | 117.500 |
| `legal_via_actor_observation` | 164.054 | 47.072 | 3.49× | 71.31% | 51.584 |
| `ordinary_call` | 257.872 | 145.804 | 1.77× | 43.46% | 149.583 |
| `invalid_action_rejection` | 146.649 | 31.965 | 4.59× | 78.20% | 38.541 |
| `automatic_flop_after_bb_check` | 479.083 | 234.463 | 2.04× | 51.06% | 253.375 |
| `immediate_fold_settlement` | 423.829 | 311.651 | 1.36× | 26.47% | 324.042 |
| `complete_checkdown_actual_prepared_root` | 14,010.086 | 2,443.368 | 5.73× | 82.56% | 2,669.959 |
| `preflop_allin_full_runout_actual_prepared_root` | 1,278.625 | 936.994 | 1.36× | 26.72% | 968.000 |
| `complete_bet_call_sequence_actual_prepared_root` | 7,758.383 | 1,925.451 | 4.03× | 75.18% | 1,943.584 |
| `public_projection` | 166.179 | 48.703 | 3.41× | 70.69% | 53.208 |
| `immutable_fork` | 152.164 | 38.240 | 3.98× | 74.87% | 44.041 |
| `branch_raise_history_2` | 631.583 | 205.319 | 3.08× | 67.49% | 217.250 |
| `branch_raise_history_10` | 3,159.653 | 424.056 | 7.45× | 86.58% | 462.750 |
| `branch_raise_history_30` | 17,059.083 | 974.778 | 17.50× | 94.29% | 1,031.542 |
| `branch_raise_history_60` | 58,152.889 | 1,792.875 | 32.44× | 96.92% | 1,853.125 |
| `branch_raise_history_90` | 122,713.111 | 2,620.403 | 46.83× | 97.86% | 2,698.209 |

Negative reduction means a measured regression; initialization adds capability overhead.

Typed actual replay: audited all-state output **7.763 ms**, trusted final-only **1.988 ms**; evidence semantics equal, output retention differs.

JSON parse+actual replay: audited all-state output **8.713 ms**, trusted final-only **2.732 ms**; evidence semantics equal, output retention differs.

Sustained identical fixed-schedule simulation: **69.39 → 393.53 complete hands/s**,
**5.67×**, **467.12% throughput increase**. This is not training throughput.

| Investigation target | Measured trusted result | Outcome |
| --- | --- | --- |
| Same complete checkdown+observations <3ms | 2.443ms | ACHIEVED |
| Same raise after90 actions <5ms | 2.620ms | ACHIEVED |
| Same sustained schedule >350hands/s | 393.53hands/s | ACHIEVED |

Targets apply to median stated local workloads, not universal per-request latency.
Initialization regressed3.50%; there is no blanket speedup claim.

## Resource and concurrency evidence

[Standalone final memory](benchmarks/v0.3e-memory-resources.json): retaining1,000
siblings after0/2/10/30/60/90 actions traces0.911/1.039/1.167/1.487/1.967/2.447MB
incremental allocations. Mixed-depth9,996 nodes plus4 prepared parent states=10,000
retained states: **8.023MB current/8.027MB peak traced**, **63.947MB process RSS**.
Retaining100 complete paths/900 stable states traces2.860MB; discarded100-hand
workload traces0.576MB before collection (may include garbage awaiting default GC).
Current traces are not a deep retained-object-size graph; shared objects/allocator
retention make naive summed sizeof misleading. Deep exclusive retained size was not
measured. Process RSS does not necessarily fall after objects are freed.

Current RSS uses ps RSS KiB×1024; peak RSS uses ru_maxrss bytes on macOS, KiB×1024
on Linux. Trace parents/input excluded, RSS includes interpreter/modules/allocator.
Tracemalloc peaks include transient allocations and tracing/ps overhead. These are
not an absolute engine memory guarantee. Initial [memory pilot](benchmarks/v0.3e-memory-pilot.json)
overlapped a short test run; preserved but superseded by the standalone run above.

[Replay resources](benchmarks/v0.3e-replay-resources.json): normal,90-action partial,
and legal trailing-whitespace near4MiB records succeed; oversized/deep records reject
with resource-budget; duplicate fields reject malformed. Near-byte test does not
claim maximal semantic complexity. Actual final-only reconstruction retains only
current state; reference90-action materialization retains91 states, ~0.773MB current/
0.830MB peak trace and24.712s with tracing (not untraced benchmark latency).
At1,024 accepted fork commands, next command rejects resource-budget and source remains
active/nonterminal. Existing8,192-event and matching codec limits/regressions remain;
no claim that8,192 events were naturally generated in a legal hand. Count caps do not
guarantee absolute runtime/RSS; full JSON decoding still materializes a bounded tree.

[Reviewed concurrency](benchmarks/v0.3e-concurrency-reviewed.json) compares single
worker,2/4 threads and2/4 spawned processes on the same128 input hands, with exactly
one intentional evaluator failure and127 completions each. Inputs/IDs/private seeds
are assigned by index; results reconcile deterministically by index and canonical
full replay-evidence digest, independent of scheduling. Every hand gets independent
engine/evaluator state; handles/history are not shared or pickled. Global RNG unchanged.
No cross-hand leakage or failure propagation observed in this bounded test.

| Method | Workers | Complete hands/s | Parent elapsed s | Sampled whole-family RSS MB |
| --- | ---: | ---: | ---: | ---: |
| single | 1 | 313.74 | 0.4048 | 43.17 |
| thread | 2 | 325.90 | 0.3897 | 46.63 |
| thread | 4 | 316.98 | 0.4007 | 47.61 |
| process | 2 | 328.92 | 0.3861 | 152.14 |
| process | 4 | 421.43 | 0.3014 | 251.51 |

Elapsed includes process startup, worker/import/IPC work and canonical digest encoding;
not comparable to sustained microbenchmark throughput. GIL limits CPU thread scaling;
no promised parallel speedup from a short sample. Whole-family ps sampling includes
helper/resource-tracker/ps descendants and can miss transient peaks. Separately summed
observed parent+worker peaks cover only those PIDs and are **not** a bound on full-
family RSS. Both views remain far below4GiB experiment ceiling. No distributed,
GPU, external compute or paid dependencies.

## Critical review and corrected issues

Targeted local source review checked capability issuance/ownership/immutability,
actual replay vs cached audit, legal checks, exact state/event/hash compatibility,
helper extraction behavior, hidden projection, resource failures and evidence provenance.
This is not external certification. No confirmed production poker-rule/evaluator/
replay-format defect was found; no unnecessary optimization/refactor was introduced.
Preservation audit confirms72 historical source/config/evidence files byte-identical
to alpha.4 (excluding the two deliberate helper extractions); all existing lifecycle
function bodies/reference engine methods are AST-identical except the shared selected
projection delegation. The extracted projection body is AST-identical to its original.
Measured production fingerprints match current source files.

A confirmed **experiment-reporting defect** treated summed selected process peaks as
conservative aggregate memory without including helper processes. Fix8f550d4 clearly
separates parent/worker peaks from sampled full-family RSS, follows all descendant
levels, and tests helper/deep ancestry, budget failures and2/4-thread isolation. The
[earlier raw concurrency run](benchmarks/v0.3e-concurrency-resources.json) is preserved
as historical pre-correction evidence; use the reviewed artifact for current reporting.

One local test failed because the sandbox blocks ps; the normal worker unit test now
uses real peak RSS as a conservative guard. Dedicated resource experiments use actual
current RSS without substitution. That was an environment/test-boundary correction,
not a simulator result. The memory pilot was repeated without test overlap. All raw
pilot evidence remains available and is explicitly distinguished from final evidence.

## Budgets, readiness and remaining limits

Single substantive experiments,180s initial benchmark caps/600s supervisor validation
caps,540s internal tree/sample checks,10,000 retained states maximum,1GiB conservative
per-process sub-ceiling and4GiB aggregate experiment ceiling. Actual counts/times/RSS
are in artifacts. Polling/checkpoints are observations and early-stop checks, not
allocator-enforced universal hard limits; concurrency sampled peaks may miss transients.
All experiments completed within their declared local budgets; tree intentionally stops
at10,000 nodes. No budget failure is relabeled as a terminal game.

See [formal readiness matrix](training-readiness-v0.3e.md): small formally specified
game research **LIMITED**, bounded heads-up NLHE **LIMITED**, large-scale solving/
neural training **NOT EVALUATED / not ready**. Correctness gates pass within finite
coverage, while information-set proof, huge-tree memory, sustained concurrency and
algorithmic scale remain limited/unestablished. No strategic strength or full decision
latency measured. Historical evaluator bottleneck remains historical, current per-street
validation/hash/tuple costs remain material. Caller-owned uniqueness, compatible
semantic evaluator, caller-attested replay metadata and nonauthenticated evidence remain.
No external mutable bankroll, multiway betting, strategy/training/API/UI. License
undecided; existing Node.js action warnings nonblocking.

## Files and history

New core: trusted_hand.py and information_set.py; existing hand_engine.py and
hand_replay.py only share projection/codec helpers while preserving audited defaults.
New scripts: profile_full_hand, readiness_workloads, benchmark_readiness,
validate_readiness, resource_readiness and profile_readiness. New test_trusted_hand
and core-only import/installed-wheel smoke extensions. New ADR0008, acceptance,
information-set, readiness and validation documents, raw baseline/profile/equivalence/
performance/resource/concurrency artifacts. README, CHANGELOG, AGENTS, architecture,
roadmap and future-optimizations updated. Historical source/math/rules/provider,
ADRs0001–0007, reports, references, fixtures and raw artifacts remain preserved.

Incremental commits: fdcf997 acceptance/scope;00bed44 baseline/profile selection;
b69764d capability execution/information contract/regressions;e3061d2 bounded evidence;
8f550d4 resource critical-review correction; final documentation/CI commit recorded
in the PR. Publish feature PR and verify all six exact-head CI jobs, then stop for
owner approval. No merge/tag/release/version bump is authorized.
