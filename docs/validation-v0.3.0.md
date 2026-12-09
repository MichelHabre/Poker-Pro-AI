# V0.3.0 candidate — consolidated simulator validation

Date: 2026-12-09. Status: consolidation development/validation and PR review candidate,
not final technical/publication approval. Branch `feature/v0.3.0-consolidation`.
Baseline: alpha.5 `c3d43df6de2cd7baf006495c295d3e3e89a8a577`; package **0.3.0a5**.
Intended separately approved release: v0.3.0 — Poker Simulation Engine, Python0.3.0,
regular pre-1.0 research release, not production certification or completed poker AI.

## Consolidated architecture review

[Critical review](review-v0.3.0.md), [architecture](architecture.md),
[static import audit](benchmarks/v0.3.0-architecture-audit.json),
[ADRs0001–0008](decisions/0008-trusted-execution.md).

All30 production modules use an acyclic static import graph, documented layer
boundaries and standard-library-only core; no core filesystem/network/dynamic import
or execution calls were found by the static audit and targeted manual review.
Static checks are not proof against hostile code/introspection. PokerKit0.7.8 remains
optional behind HandEvaluator, with PP-only types at the port and no complete
upstream simulator adoption. No new dependency or production modification.

The five V0.3 submilestones compose game schema1, betting2, settlement1, full-hand1,
replay1 and DecisionInformation1. These are independent contract versions, not a
single global schema. PP owns nlhe-cash-v1 rights/accounting/lifecycle; both execution
paths share the same authoritative reducer/lifecycle/settlement. HandEngine is the
fully audited reference and untrusted-state boundary; TrustedHandEngine inherits
engine-established provenance through immutable owner-local handles. No public
unrestricted skip flag, arbitrary FullHand conversion, global registry or unbounded
cache. Existing betting/physical/chip/settlement checks remain enabled.

## Cross-module integration and mathematical assumptions

New `tests/test_simulation_pipeline.py`: **16 cases**. Twelve scenarios cross both
buttons, stacks200/200,7/200,200/7 and either AA/KK on a fixed low board or a board-only
royal-flush tie. Explicit full decks drive blinds, two-round private dealing, actor
observations/legal bounds, DecisionInformation, prescribed check/call street progress,
river all-in bet/call, unmatched returns, actual settlement and both replay paths.
Four cases compare private-seeded audited/trusted initialization with the identical
explicit Deck input, both buttons/seeds0 and20261209, without ambient RNG mutation.

At every decision boundary compare complete state, public/player views, legal bounds,
remembered information and replay evidence. Primitive independent deal/cashflow,
best-of21 rank and unit-height payout references are reused, not replaced with
shared-rule agreement. Terminal checks require exact supply conservation, zero-sum
profits, full-hand refund reconciliation and no double-credit of old returns.

At the river, selected own cards/board plus an **explicit privileged fixture opponent**
feed the existing range/equity port; this is offline scenario analysis, not a policy
that knows hidden cards. Exact terminal common-pot shares feed TerminalCall and
value_equity. The matched pot excludes the part of an overbet that will be returned.
Expected call receipts minus new call cost equal final whole-hand profit **plus sunk
prior contributions**. Ordinary equity cannot be reinterpreted as unequal-contribution
side-pot payout. These deterministic fixtures need no future betting assumption;
other terminal models retain their explicit assumptions and behavioral uncertainty.
The one remaining zero-card runout is enumerated, and board-only shares stay fractional.
No estimated/assumed equity is converted into a strategic recommendation.

Retained822 normal tests include both-button default/tiny/unequal stacks, folds on
preflop/flop/turn/river, pre/postflop all-ins, complete showdown/ties, unmatched/blind
returns, sibling immutability, illegal/stale/wrong-hand/wrong-branch/wrong-actor
requests, fixed safe error values, hidden-information equivalence, exact equity/MC
and sampling/affine uncertainty. Existing information-key tests distinguish remembered
histories with identical present finances and exclude operational identities/hidden
cards. No existing test, reference or mathematical formula was removed or changed.

## Executed automated validation

Local macOS15.7.3 arm64 / Apple M4 Max36GiB; pytest8.4.2, mypy1.18.2, PokerKit0.7.8.

| Runtime | Full normal suite | Notes |
| --- | --- | --- |
| CPython3.11.18 | **838 passed,1 slow deselected;25.04s** | Refreshed installed editable metadata0.3.0a5 |
| CPython3.12.16 | **838 passed,1 slow deselected;22.81s** | `.venv`; all822 retained+16 integration cases |
| CPython3.13.18 | **838 passed,1 slow deselected;24.70s** | Refreshed installed editable metadata0.3.0a5 |

Strict mypy passes **30 production modules /22 scripts**; pip check passes.
[Structured regression record](benchmarks/v0.3.0-regression-validation.json) retains
counts, durations and initial environment failures.
Retained exhaustive test on3.12: **1 passed,838 normal deselected;24.37s**.
It independently classifies **2,598,960** five-card hands and all **7,462** complete
category/kicker comparison keys and their ordering. Counts high-card through straight
flush:1,302,540;1,098,240;123,552;54,912;10,200;5,108;3,744;624;40.
The independent sampled seven-card, probability, equity, MC calibration, decision EV,
per-chip settlement and full-hand references remain in the full normal suite.
No new Monte Carlo calibration or exhaustive seven-card experiment was run.

Initial auxiliary3.11/3.13 runs each had837 passes/one installed-version assertion
failure because those reused environments still advertised0.2.0. Refreshing their
editable installations fixed the environment; no test/production behavior was
changed to conceal the failure. Initial bounded-tree computation could not emit an
artifact because sandbox sysctl metadata access was denied; rerun with authorized
hardware access completed. No incomplete attempt is counted as passed evidence.

## Rerun audited/trusted equivalence and retained expanded evidence

Unchanged `scripts.validate_readiness` rerun with tree limit1000 and random limit100,
600s supervisor/540s internal budget per job,64-action sampled-hand cap. Source and
production fingerprints are in separate raw artifacts:

- [Tree rerun](benchmarks/v0.3.0-tree-validation.json): **1,000 visited states**,
  368 generated edges,632 roots/632 fully explored configurations, zero pending
  frontier at this prefix stop;816 terminals/actual replay checks,184 folds/632
  showdowns,736 injected rejections. Maximum1 accepted action: this lexicographic
  prefix mostly exercises short-stack roots, not broad long-history exploration.
- [Random rerun](benchmarks/v0.3.0-random-validation.json): **100 attempted/completed
  hands**,379 accepted actions,1,516 injected rejections,100 wrong-sibling rejections,
  105 complete/partial replay checks,71 folds/29 showdowns; decision counts188/91/62/38
  across preflop/flop/turn/river, max8 actions. Private schedule seed2026120903;
  alternating buttons, mixed default/unequal stacks and fixed passive/max/fold/random
  fixture schedules. Test workloads are not strategic policies.
- Prior **10,000-node** artifact and **1,000-hand** artifact are retained unchanged,
  **not rerun**: [tree](benchmarks/v0.3e-tree-validation.json),
  [random](benchmarks/v0.3e-random-validation.json). The historical tree left **five
  frontier nodes** at its cap. Finite coverage does not prove full-game equivalence.

All comparisons include exact legal descriptors, cards/chips/refunds, public bindings,
event histories, selected observations, settlement/profits and canonical full replay.
Separate independent physical/financial/ranking/payout checks supplement shared rules.
Expanded historical memory/concurrency/profile experiments were not automatically
repeated because no production change or regression warranted their cost.

## Replay and information contract compatibility

Both alpha.4 synthetic fixtures remain byte-identical and pass actual audited
all-state and trusted final-only replay, canonical reserialization, same evaluator
identity/deterministic best-five, schema/rules/bindings/events. Retained tests cover
partial opt-in, malformed/tampered/duplicate/oversized/deep/unknown replay rejection
and parser/count budgets. New pipeline checks actual complete terminal replay and
seeded partial reconstruction. All-state returns initial plus each accepted-command
boundary; final-only returns one owner-local handle. Retention contracts differ,
although commands/evidence semantics match. Cached audit is not semantic reevaluation;
consistent replay is not authentication of caller-attested metadata or coherent
replacement of the whole record.

DecisionInformation1 is unchanged: selected acting-player own cards/public board,
initial position/blinds/stacks, exact finances/legal bounds/full remembered betting
sequence; no hand/branch IDs/revisions/digests/source/seed/deck/burn/hidden opponent.
The conditional recall argument is unchanged and assumes the current heads-up,
single-board/no-new-private-information model. No full-game machine-checked proof,
card/suit/bet abstraction or game-theoretic framework is established.

## Bounded equivalent-workload performance regression

Unchanged `scripts.benchmark_readiness --mode audited|trusted --hands300`, run
**sequentially without test/validation overlap**,180s supervisor cap per mode.
Apple M4 Max36GiB, macOS15.7.3 arm64, CPython3.12.16/PokerKit0.7.8. Configuration
200/200, blinds1/2,button0, explicit micro deck seed17. No optimization was performed.

Median batch-mean operation times, **microseconds**:

| Workload | Audited | Trusted |
| --- | ---: | ---: |
| Initialization | 112.675 | 113.992 |
| Actor observation/legal | 165.443 | 45.939 |
| Ordinary call | 257.368 | 145.714 |
| Complete checkdown with observations | 13955.568 | 2429.721 |
| Raise after90 actions | 123742.097 | 2587.681 |
| Complete preflop all-in runout | 1287.674 | 919.579 |
| Actual replay (different retention) | 7776.892 | 1993.308 |

Sustained: **69.68 audited /394.90 trusted complete hands/s**.
Ordinary10 warmups,five×30; long history3 warmups,five×3. Separate31/11 operation
samples record p50/nearest-rank p95; separate10/3 traced operations record allocation
peaks. Prepared inputs excluded except initialization; default GC, one process,
discarded outputs. Actual evaluation/actor observation included in complete checkdown
and sustained. Sustained10 warmups,three×300 fresh IDs/metadata/initialization/eight
actions/evaluation/settlement over32 prepared decks. Actual replay uses compatible
evaluation but final-only/all-state output retention differs. These are neither
production tail guarantees, full strategic decision latency nor training throughput.

Raw [audited](benchmarks/v0.3.0-audited-workloads.json) and
[trusted](benchmarks/v0.3.0-trusted-workloads.json) artifacts preserve all batches,
separate samples/allocations, environment, source/working-tree metadata and fingerprints.
All job medians versus V0.3E range−3.95%..+3.12% audited and−2.41%..+1.23% trusted.
With production/harness bytes unchanged, these small differences provide no evidence
of a material implementation regression; a single local recheck does not establish
statistical equivalence or guarantee future hardware performance. No tuning to figures.

Historical V0.3E results stay distinct: checkdown14.010/2.443ms, raise-after90
122.713/2.620ms, sustained69.39/393.53hands/s; initialization109.267/113.086µs
(**3.50% regression**). Three investigation targets were achieved on those workloads.
Current checkdown2.430ms/raise2.588ms/394.90hands/s also fall within them.

## Packaging, versions, preservation and publication

Fresh no-pip venvs on3.11/3.12/3.13 install the built wheel using only local files,
run `-I scripts/smoke_distribution.py --expected-version 0.3.0a5` first without
PokerKit and then with0.7.8; all **six modes pass**, including core operation,
PEP561 marker/package discovery, empty mandatory requirements, actual complete-hand
optional evaluation and both replay modes. Dependency checks pass for each mode.
[Installed evidence](benchmarks/v0.3.0-installed-validation.json).
Source archive final contents and rebuild validation are recorded in
[packaging evidence](benchmarks/v0.3.0-packaging-validation.json).
No registry publication or license selection. THIRD_PARTY_NOTICES remains unchanged.

[Exact future version-alignment inventory](version-alignment-v0.3.0.md) keeps current
metadata/assertions/wheel configuration **0.3.0a5**. Alignment to0.3.0 is a separately
approved release-preparation step. [Ten historical annotated objects and targets](benchmarks/v0.3.0-historical-tags.json)
are preserved along with all nine existing GitHub releases and all commits, original tests, references, fixtures,
reports and raw artifacts. New measurements do not overwrite old artifacts or relabel
historical package versions. Final preservation evidence is in the PR.

The preservation audit compares every original tracked file except the six explicitly
authorized current-documentation files: **150 existing files byte-identical**. All
production, original tests, scripts, configs, historical specs/reports/references/raw
artifacts are included; measured production/harness fingerprints still match.

Final-head branch and PR CI must pass Python3.11–3.13, strict typing, both wheel modes
and exhaustive3.12 before review completion. Exact post-commit run links/head are
recorded in the PR to avoid stale-head claims in committed evidence. No merge,
version bump, tag or release before separate final technical/publication approval.

## Known limitations and future gates

Readiness remains small formally specified imperfect-information game preparation
**LIMITED**, bounded heads-up NLHE research **LIMITED**, large-scale NLHE solving/
neural training **NOT EVALUATED / NOT READY**. [Approved matrix](training-readiness-v0.3e.md)
is unchanged. Exactly two executable seats;2–9-player settlement is independent math,
not multiway betting. Current-street validation, bindings and tuple allocations grow
with history; audited full-history reconstruction remains expensive. Deterministic
compatible evaluator, caller-owned unique hand/branch identities, caller-attested
metadata, supported-interface trust rather than hostile-Python sandboxing, unauthenticated
replay, bounded resource observations/limited concurrency and no mutable external
bankroll all remain. No established strategy/GTO/trained intelligence/full decision
latency. Project license is undecided. Node.js Actions warnings remain nonblocking.

Retained resource evidence: approximately8.023MB incremental traces/63.947MB RSS for
10,000 retained states; corrected whole-process-family sampled concurrency RSS below
252MB against4GiB ceiling, not an allocator-enforced guarantee. Historical selected-PID
peaks cannot upper-bound whole-family RSS; pilot/pre-review records remain qualified.
No new memory/concurrency scaling claim. V0.3E profiling attributed~95% inclusive
checkdown to redundant full-hand audit before optimization; historical~95% evaluator
profile is another workload. Inclusive costs overlap, not summable.

[Roadmap](roadmap.md): after separately approved consolidation publication, V0.3F
Visual Simulator Playground is next and requires separate scope/dependency/hosting/
numbering/deployment approval. Engine authority must stay independent of a graphical
interface. No UI/API/hosting, new variants/multiway execution/evaluators/optimization,
strategy/CFR/self-play/learning or V0.4 is implemented. Total paid-service expenditure:**$0**.
