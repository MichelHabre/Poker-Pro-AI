# v0.3.0-alpha.5 — Simulator Optimization & Training Readiness Assessment

Approved V0.3E prerelease, Python package **0.3.0a5**. All three local investigation
targets were achieved. Approval covers optimized heads-up simulation and a bounded
readiness assessment, not unrestricted training readiness or strategic intelligence.
Total paid-service expenditure: **$0**. No PyPI publication or new dependencies.

## Implemented architecture and compatibility

**HandEngine remains the fully audited reference and untrusted-FullHand validation
boundary. TrustedHandEngine issues engine-owned immutable execution handles**, never
privileges an arbitrary FullHand through supported construction/replacement/import.
There is no unrestricted public skip-validation option, global trust registry or
unbounded cache. Ownership is a supported-interface boundary, not a hostile-Python
sandbox. Private object mutation/introspection or malicious injected Python are not
sandboxed. Handles are privileged values, not policy inputs or pickled process payloads.

Both paths reuse the same authoritative betting/lifecycle mechanics. The trusted path
inherits already-established full-hand provenance instead of repeatedly reconstructing
history. **All existing betting, physical-card, chip-accounting and settlement checks
remain enabled**, including legal bounds, refunds, atomic rejection and immutable
sibling isolation. Rules stay **nlhe-cash-v1**, executable simulation **heads-up only**;
general **2–9-player settlement mathematics** remains independently supported.

Actual-evaluator **final-state-only replay** reconstructs commands and system evidence,
invokes compatible deterministic evaluation and compares the full ReplayRecord before
issuing a trusted result. Existing **all-state replay** remains available. The output
contracts retain different amounts of state; their output-allocation workloads are
not identical. Canonical serialization, schema, bindings, event numbering and best-five
representative semantics remain compatible. Partial replay is explicit opt-in; fixed
errors and all existing JSON/event/command limits remain. Cached structural/provenance
audit is not independent semantic reevaluation. Metadata remains caller-attested;
replay consistency is not cryptographic authentication.

**DecisionInformation version1** is approved for research preparation. It retains
legitimate own cards/public board, initial position/blind/stack parameters, public
finances, exact legal descriptors and the complete remembered public betting sequence.
Operational IDs/namespaces/branch labels/revisions/digests/source/metadata and hidden
hands/deck/burns/RNG are excluded. Different remembered histories are not merged solely
because current finances/board match. The documented **conditional perfect-recall
argument** depends on the single-board/current-rules/observation model; it is not a
machine-checked full-game proof, strategy abstraction or completed game-theoretic
framework. No CFR, training, strategic algorithms or learned policy is implemented.

PokerKit **0.7.8** remains optional HandEvaluator and research infrastructure. No
production PokerKit simulator adoption, mandatory runtime dependency, new provider
or native compilation. Evaluator semantics/identity remain unchanged.

Approved [ADR0008](decisions/0008-trusted-execution.md),
[information-set specification](information-set-v1.md),
[readiness assessment](training-readiness-v0.3e.md),
[architecture](architecture.md), [lifecycle](lifecycle-v1.md),
[replay specification](replay-format-v1.md), [rules](game-rules-v1.md).
All historical architectural decisions/evidence remain preserved.

## Profile-led selection and measured performance

The unchanged V0.3D harness was reproduced before production optimization, with
separate [reproduced baseline](benchmarks/v0.3e-reproduced-baseline.json) and unchanged
historical artifacts. [Baseline profiles](benchmarks/v0.3e-baseline-profiles.json)
identify repeated full-hand audit as ~95% inclusive checkdown cost; actual evaluator
~1.8%, not the historical ~95% evaluator bottleneck from another workload. Inclusive
costs overlap and must not be summed; raw exclusive costs/call counts remain available.
[Optimized profiles](benchmarks/v0.3e-optimized-profiles.json) show evaluation ~10.5%
of checkdown after removal of redundant reconstruction. Further evaluator, incremental
betting-validator, persistent-history and hashing optimizations were deferred: the
narrower change met targets without expanding correctness/compatibility risk.

Equivalent workloads on **Apple M4 Max, 36 GiB, macOS15.7.3 arm64, CPython3.12.16,
PokerKit0.7.8**; stacks200/200, blinds1/2, button0, prepared microbenchmark deck17.

| Same workload | Fully audited | Trusted | Improvement |
| --- | ---: | ---: | ---: |
| Complete checkdown with observations | 14.010 ms | 2.443 ms | 5.73×; 82.56% lower latency |
| Raise after90 actions | 122.713 ms | 2.620 ms | 46.83×; 97.86% lower latency |
| Sustained fixed-schedule simulation | 69.39 hands/s | 393.53 hands/s | 5.67×; 467.12% higher throughput |
| Initialization | 109.267 µs | 113.086 µs | **3.50% latency regression** |

Targets **<3ms checkdown**, **<5ms90-action raise**, **>350hands/s** were achieved
for the stated median local workloads, not universal request-latency guarantees.
No blanket performance improvement is claimed. Initial fork and long-history raise
are distinct workloads. **Actual evaluation and actor observation queries are included
in the equivalent complete-checkdown and sustained workloads.** The prescribed bet/
call sequence has eight actual actions/evaluation but excludes observation queries.

Ordinary operations:10 warmups, five batches×30 operations; long history:3 warmups,
five×3. Report median batch means. Separate31/11 per-operation samples give sampled
p50/nearest-rank p95, not production tail guarantees; separate10/3 traced operations
record allocation peaks. Default GC/single process/discarded outputs. Prepared deck/
root/evidence/JSON excluded except initialization. Sustained:10 warmups, three×300
fresh caller-assigned IDs/metadata/init/observation/action/actual evaluation/settlement,
32 prepared deck seeds. Source revisions, dirty status, SHA256, environment and raw
batches are retained. No benchmark was rerun or relabeled during publication.

[Audited raw workloads](benchmarks/v0.3e-audited-workloads.json),
[trusted raw workloads](benchmarks/v0.3e-trusted-workloads.json),
[complete methodology and measurements](validation-v0.3e.md).
Actual all-state and final-only replay both compare full evidence, but retain different
outputs; their allocation costs are explicitly distinguished. Simulation throughput
is **not** AI training throughput or established full strategic decision latency.

## Independent validation and automated checks

- **822 normal tests**, all720 retained cases plus102 new; local final implementation
  normal run22.22s. Release-preparation and post-merge/tag counts are verified separately.
- Retained exhaustive **2,598,960 five-card hands /7,462 fully ordered comparison
  values**, one slow test, local final implementation24.29s. Independent seven-card,
  equity/math, card/cashflow and unit-height payout references remain unchanged.
- Strict mypy **30 production modules /22 scripts**, dependency validation, Python
  **3.11/3.12/3.13**, both core-only/optional installed-wheel modes. Durable synthetic
  replay fixtures remain byte-identical and retain original runtime/source provenance.
- **10,000 visited nodes**,8,922 generated edges,1,083 roots/1,082 fully explored
  configurations; **five frontier nodes remain at the declared cap**.6,401 terminal
  hands/replay checks (3,595 folds/2,806 showdowns),14,396 injected rejections.
- **1,000 attempted/1,000 completed randomized hands**,3,869 accepted actions,15,476
  injected rejections,993 wrong-sibling rejections,1,050 complete/partial replay checks;
  709 folds/291 showdowns, all four decision streets, maximum11 actions/cap64.
- Exact state, private dealing, legal descriptors, observations, chip/refund/card
  partition, terminal/evaluation/exposure/balance/profit/event/binding/replay equality
  is supplemented by separate independent references. Shared-rule agreement alone
  is not independent correctness proof. Both successful/rejected paths, direct/
  modified/untrusted state construction, ownership, failure sanitization, all-in runouts
  at every street/both buttons and operational/hidden-info equivalence are covered.

[Tree evidence](benchmarks/v0.3e-tree-validation.json),
[randomized evidence](benchmarks/v0.3e-random-validation.json),
[technical validation report](validation-v0.3e.md),
[acceptance and budgets](acceptance-v0.3e.md).
Finite coverage is not exhaustive full-game NLHE validation or external certification.

Approved-head [branch CI](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/48203709843)
and [PR CI](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/48203716388)
passed all six jobs:822 normal tests per runtime, strict typing and both wheel modes;
Python3.12 exhaustive tests passed in83.27s/81.69s. Final release-preparation,
merged-main and tag CI identifiers/results are recorded in the official prerelease;
those post-commit results are verified, not inferred from older green checks.

Implementation merged-main [CI48355722188](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/48355722188)
passed all three jobs at a4034fd. Local release-preparation validation passed822
normal tests in21.37s, exhaustive1 test in23.60s, strict typing30/22, dependency check,
both isolated installed-wheel modes at0.3.0a5 and source-archive evidence/fixture inclusion.

## Resource, memory and concurrency evidence

[Standalone retained-state memory](benchmarks/v0.3e-memory-resources.json):9,996
mixed-depth nodes+four prepared parents=**10,000 states**, approximately **8.023MB
incremental traced allocations /63.947MB process RSS**. Retaining1,000 siblings after
0..90 actions traces0.911..2.447MB; retained complete paths and discarded states are
recorded separately. Traced current/peak allocations, current RSS and process peak
RSS are distinct. Deep exclusive object-graph size is not measured; sharing and
allocator retention make naive sizeof sums misleading. RSS need not fall on freeing.

Current RSS uses ps KiB×1024; ru_maxrss is bytes on macOS/KiB×1024 Linux. Parent/input
storage excluded from incremental traces, included in RSS. Trace peaks include
transient allocations; neither is a universal allocator-enforced guarantee.

[Reviewed concurrency](benchmarks/v0.3e-concurrency-reviewed.json): same128 inputs,
**127 complete hands and one isolated intentional evaluator failure** per single-worker,
2/4-thread and2/4-spawned-process workload. Canonical evidence reconciles identically
by input index independent of scheduling. Private RNG/evaluator/history ownership is
independent; no ambient RNG mutation or cross-hand leakage observed. Parent elapsed
includes spawn/import/IPC and evidence digest work, not the sustained workload above.
Thread scaling is limited by the GIL. The short sample does not establish unrestricted
concurrency, sustained service readiness or large-scale feasibility.

Sampled whole-process-family RSS stayed **below252MB** against an explicit **4GiB
experiment ceiling**. Corrected methodology includes helper/resource-tracker/ps
process descendants. Separately summed observed parent/worker peaks cover selected
PIDs only and are not an upper bound on whole-family RSS; sampling can miss transients.
The [pre-review concurrency artifact](benchmarks/v0.3e-concurrency-resources.json)
and [memory pilot](benchmarks/v0.3e-memory-pilot.json) remain preserved with documented
limitations. The pilot overlapped verification and was repeated standalone. Review
fix8f550d4 corrects aggregate-RSS reporting with descendant/budget/thread regressions.
A sandbox-restricted ps unit-test guard uses real peak RSS; actual resource experiments
measure current RSS without that substitution. No simulator-rule defect was confirmed.

[Replay resources](benchmarks/v0.3e-replay-resources.json) preserve near-byte-budget,
long valid/partial, oversized/deep/malformed, command-limit and retained-replay-state
observations. At1,024 accepted commands, the next command rejects with a fixed budget
error while the source stays active, never a fabricated terminal outcome.4MiB JSON,
100,000 values, depth48 and8,192-event caps remain unchanged. Byte/count/checkpoint
limits and sampled RSS do not guarantee absolute runtime/RSS. All experiments use
stated local budgets; no external/distributed compute or paid service.

## Approved readiness and remaining limitations

| Research level | Approved assessment |
| --- | --- |
| Small formally specified imperfect-information game preparation | **LIMITED** |
| Bounded heads-up NLHE research | **LIMITED** |
| Large-scale NLHE solving/neural training | **NOT EVALUATED / NOT READY** |

The completed simulator supports bounded research preparation; it is **not a trained
strategic poker engine**. Preserve heads-up-only execution, no multiway betting or
mutable external bankroll; caller identity/metadata obligations; deterministic
compatible evaluator requirements; supported-interface trust rather than sandboxing;
unauthenticated replay consistency; bounded observations rather than resource guarantees.
Current betting validation, public hashing and tuple copying still grow with history;
future incremental history optimization remains a candidate, not implemented here.
The audited reference retains its original expensive history reconstruction. Historical
evaluator bottleneck evidence remains historical and workload-specific.

No established strategic strength, GTO convergence, trained intelligence, unrestricted
training readiness or full strategic decision latency. Project license remains
undecided. Existing Node.js/punycode Actions warnings remain nonblocking.

[Consolidated V0.3.0 checklist](release-v0.3.0-checklist.md) is **planning only**:
separate scope/final technical/publication approval, cross-module review, full retained
regression/exhaustive/equivalence checks, wheel/source packaging, durable replay,
documentation/architecture/version consistency and historical evidence preservation.
No consolidation implementation or v0.3.0 tag is authorized here.

[Roadmap](roadmap.md#proposed-v03f--visual-simulator-playground) preserves sequence:
alpha.5 publication → separately approved consolidatedv0.3.0 → separately approved
V0.3F browser graphical heads-up playground → V0.4 research under applicable approval.
Proposed manual simulated actions/scripted opponents, cards/stacks/pots/streets,
engine-derived legal controls, event/calculation inspection and replay keep player/
privileged views separate and engine authority independent. No duplicated poker
rules, recommendations or misleading trained-AI claims. Hosting, dependencies,
implementation, release numbering and deployment need separate approval; prefer free
solutions. No playground/web/API/deployment is implemented during publication.

## Permanent publication record

[Implementation PR #17](https://github.com/MichelHabre/Poker-Pro-AI/pull/17), approved
head **05fbb153274b35ad47365a4dd15a67ba15f9c32f**, merged as
**a4034fdff348044b6ef4a801bf942fa6316d958e**, preserves six incremental commits.
Release preparation changes metadata/assertions/smoke configuration and documentation
only; production, historical reports, mathematical references, durable fixtures and
all raw artifacts remain unchanged. All nine previous tags/releases remain intact.

The [official GitHub prerelease](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.3.0-alpha.5)
records release-preparation PR/head/merge, final validated commit, annotated tag object
and verified main/tag CI after those steps complete. No force-push/history rewriting.
Total paid-service expenditure: **$0**. No consolidatedV0.3.0, V0.3F or V0.4 begun.
