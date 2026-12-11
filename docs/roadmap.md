# Proposed roadmap

V0.1 and all three initial mathematical submilestones are complete:
V0.2A cards/decks/evaluation (v0.2.0-alpha.1), V0.2B probability/equity
(v0.2.0-alpha.2), V0.2C expected value/decision mathematics (v0.2.0-alpha.3,
Python 0.2.0a3). Their separate prereleases remain preserved. Consolidated
v0.2.0 Mathematical Foundation is the approved regular release (Python 0.2.0),
remaining pre-1.0 research. V0.3A is completed as v0.3.0-alpha.1 (Python 0.3.0a1); V0.3B is completed as v0.3.0-alpha.2 (Python 0.3.0a2); V0.3C is completed as v0.3.0-alpha.3 (Python 0.3.0a3); V0.3D is completed as v0.3.0-alpha.4 (Python 0.3.0a4); V0.3E is completed as v0.3.0-alpha.5 (Python0.3.0a5); consolidated V0.3.0 is released (Python0.3.0); V0.3F is completed as v0.3.1 (Python0.3.1); V0.3F is publicly deployed and verified; further deployment changes require separate approval. V0.4A is completed with final alpha.1 publication approval; V0.4B is an authorized candidate pending independent review. No dates/strength are promised.

| Milestone | Proposed scope | Exit evidence |
| --- | --- | --- |
| V0.1 | Repository, package boundaries, tooling, research and dependency review | Installed-package architecture tests and strict typing pass; limitations recorded |
| V0.2A | Standard cards/decks and five/seven-card hand evaluation behind a library-neutral port | Exhaustive five-card distribution and independent ranking checks, sampled seven-card reference checks, reproducibility and measured benchmarks; completed formal review, exact validation and remote CI; approved prerelease v0.2.0-alpha.1 |
| V0.2B | Probability and showdown equity, exact/Monte Carlo, weighted static ranges | Exact mathematical fixtures, independent enumeration, conditioned joint sampling, uncertainty/calibration, resource caps and measured performance; final approval granted, PR #3 merged preserving all four commits; approved prerelease v0.2.0-alpha.2 |
| V0.2C (completed) | Expected value and decision mathematics | Exact distributions, terminal pot models, pairwise metrics, source-preserving equity uncertainty, independent references and measured workloads; approved PR #5 merged preserving five commits; approved prerelease v0.2.0-alpha.3 |
| v0.2.0 (completed, regular release) | Consolidate mathematical foundation without new functionality | Full regression on 3.11–3.13, independent cross-module review, wheel/source installation, fingerprint/documentation compatibility and final-head PR CI; final approval and history-preserving PR #7 merge; publication evidence in release record |
| V0.3A (completed, alpha.1 prerelease) | Game-state architecture and simulator feasibility | Immutable contracts, formal cash rules, hidden-information projection, bounded independently derived fixtures, measured prototypes; owner-approved further hybrid investigation, no production simulator |
| V0.3B (completed, alpha.2 prerelease) | Betting mechanics | Reviewed provider choice; legal actions, per-player reopening, short blinds, chip-conserving atomic betting transitions |
| V0.3C (completed, alpha.3 prerelease) | Pot construction and payouts | Main/side-pot eligibility, unmatched returns, ties, multi-odd-chip convention, conservation and independent reference checks |
| V0.3D (completed, alpha.4 prerelease) | Complete simulation and deterministic replay | Explicit/private RNG control, full system/deal/action history, round transitions, immutable branching and observation isolation |
| V0.3E (completed, alpha.5 prerelease) | Simulator optimization, independent validation and readiness assessment | Profile-led engine-owned trusted path, exact recall contract, bounded equivalence/resource/concurrency evidence and workload-specific targets; no training authorization |
| V0.3.0 (completed, approved regular release) | Consolidated simulator without new production features; Python0.3.0 | 838 normal tests, exhaustive mathematics, integration review, bounded equivalence/performance, packaging/history preservation; approved PR #19 merge365782c and separately validated release preparation/main/tag CI |
| V0.3F (completed as regular v0.3.1) | Real-engine static visual playground, Python0.3.1 | Selected Pyodide worker, Play/Spectate/Inspect/math/replay;908 Python/51 browser cases,106 native equivalence boundaries per browser; approved history-preserving publication and owner-deployed, independently verified public Pages; deployment-v0.3.1.md; see validation-v0.3f.md |
| V0.4 (research sequence) | Game theory on small formally specified games, eventually CFR | Separately approved submilestones; no NLHE strategic-strength inference |
| V0.4A (completed, approved alpha.1 prerelease) | Finite-game contracts, exact Kuhn, bounded independent full-tree validation | 55 histories,30 terminal payoffs,12 information sets,full-tree recall; validation-v0.4a.md; independent review passed at0d0d8ee, PR24 mergedd02ee10; release validation and official record retain final CI |
| V0.4B (candidate, not merged/released) | Behavioral profiles, expected strategy utility, reach and information-set-consistent best response | Specification-first ADR0011; exact profiles/reach/utility/BR/metrics; five independent fixtures/640 pure-policy values; validation-v0.4b.md; final-head CI and independent review before any merge |
| Later V0.4 research (not authorized) | Regret minimization and convergence diagnostics | Equations, independent checks, resource limits and separately approved acceptance criteria |
| V0.5 | Bounded NLHE abstraction and local self-play experiments | Documented abstraction error, resource limits, held-out evaluation; no claim of full-game equilibrium |
| V0.6 | Offline hand-analysis API and authorized training client | Versioned serialization, validation, integration tests and authorization constraints |
| Later research | Scalable solving and possibly machine learning | Separate approval, dataset rights, reproducible baselines and compute feasibility |

V0.3A selects heads-up-first standard cash NLHE, zero rake, integer units and a
100-BB default in [rules v1](game-rules-v1.md); 2–9 seat contracts do not execute
multiway play. V0.3B resolves per-street betting ownership and explicit-deck RNG isolation in ADR 0005.
Complete orchestration/private RNG integration and odd-chip settlement are now
implemented in V0.3C–E. Remaining decisions concern action abstractions, evaluation
metrics, project license and realistic zero-budget algorithmic compute limits. Resolve relevant questions
before implementation; do not silently treat multiway play as heads-up zero-sum.

V0.1 does not include poker rules, strategic recommendations, neural models, remote
service integration, scraping, large-scale data collection or training.

V0.2A excludes equity estimation, expected-value strategy, betting/game-state logic,
CFR, opponent modeling, neural networks, training, recognition, APIs and interfaces.
PokerKit evaluation adoption does not approve its full game simulator. V0.2A received
final approval and implementation PR #1 merged as `6d62be2`. The approved prerelease
is v0.2.0-alpha.1 (package version 0.2.0a1). See the
[release notes](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.2.0-alpha.1)
for validation, final release commit and CI evidence. V0.1's tag is immutable.
V0.2B was implemented independently of the full betting simulator: a showdown
scenario needs only card exclusion, static ranges, uniform board runouts and the
existing HandEvaluator port. It does not need betting state, legal actions or payouts.
V0.2C received final technical and publication approval. PR #5 merged as d149754;
a separate validated release-preparation PR precedes annotated alpha.3 tagging and
verified tag CI. Consolidated v0.2.0 received final technical/publication approval; PR #7 merged as
d51f4d2 with all four commits preserved. V0.3A is completed and publication-approved; later scopes remain gated.

Every milestone/submilestone follows the permanent [GitHub workflow](github-workflow.md):
dedicated feature branch, incremental commits, reviewed PR, passing final-head CI,
history-preserving merge after approval, immutable annotated semantic version tag,
GitHub release with validation/measurements/limits, and changelog/README/roadmap updates.
See [CHANGELOG.md](../CHANGELOG.md) and the [V0.2A review](review-v0.2a.md).

V0.2B [release notes](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.2.0-alpha.2),
[validation/review evidence](validation-v0.2b.md) and preserved raw benchmark artifacts
document the completed mathematical milestone. No strategic intelligence is claimed.
[Future optimization candidates](future-optimizations.md) record evaluator performance,
rejection efficiency, exact-enumeration scalability and memory budgeting; none is
implemented or authorized by this release preparation.

V0.2C [validation and critical review](validation-v0.2c.md) and
[ADR 0003](decisions/0003-decision-mathematics.md) distinguish implemented mathematical
models from future strategies. The [v0.2.0 publication checklist](release-v0.2.0-checklist.md) covers full regression,
documentation consistency, cross-module integration and version compatibility;
consolidation validation is complete, with results in
[validation-v0.2.0.md](validation-v0.2.0.md). The [regular release](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.2.0)
retains final-main/tag CI and release commit evidence. Future milestones need approval.


## V0.3A completed; production adoption remains gated

[ADR 0004](decisions/0004-simulator-feasibility.md) records owner approval to further investigate a PP-
owned contract/observation layer with a gated optional PokerKit simulator adapter.
No production simulator adoption occurs in V0.3A. Short-BB nominal bring-in and
multi-odd-chip mismatches must be resolved explicitly, with no silent rule changes.
Approved prerelease is v0.3.0-alpha.1 / Python 0.3.0a1. Preserve subsequent V0.4 CFR,
V0.5 bounded self-play and V0.6 offline-analysis milestones without advancing them.


## V0.3B prerequisites — authorized bounded resolution

- Final reviewed simulator architecture decision; gated hybrid investigation is
  not production adoption and must preserve PP-owned rules and contracts.
- Independently validated resolution plan for nominal short-BB and multiple odd
  chips, with no silent rule changes to match a provider.
- Private RNG isolation/concurrency design; research global patches/save-restore
  are not a production solution.
- Betting-state/per-player reopening metadata and complete state/history mapping.
- Independently derived transition fixtures and atomic invalid-action rejection.
- Explicit heads-up runtime support boundaries, seat/player and amount translation,
  hidden-information and deterministic replay requirements.
- Later branching/training suitability needs separate validation; approval of
  V0.3A does not authorize implementing any of these resolutions in publication.

The [official alpha.1 prerelease](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.3.0-alpha.1)
records implementation/release PRs, final validated commit and main/tag CI.


## V0.3B development outcome and remaining gates

[ADR 0005](decisions/0005-betting-engine.md) selects the explicitly authorized PP-
owned heads-up betting fallback after a bounded pinned-source investigation. Core
owns legality/accounting/observations and consumes an explicit deck; no production
PokerKit simulator adapter, shared globals or RNG workaround. Nominal bring-in
formulas are independently tested, including multiway rule-only fixtures. Odd-chip
resolution design is preserved for separately approved V0.3C settlement.

[Validation](validation-v0.3b.md) covers 529 normal tests, current-street origin-based
legality/accounting audit, bounded searches, random seeds, isolated observations and
measured branching/history costs. The schema-2 envelope retains schema-1 contracts.
Exactly two occupied seats execute; multiway state/rule fixtures are not runtime.
A caller-prepared postflop origin is trusted for prior history/dealing. No complete
street orchestration, replay serialization or payouts. Full large-tree/concurrency/
training integration and all future complete-simulator gates remain V0.3C/D/E work.
Final technical/publication approval authorizes alpha.2. Do not begin V0.3C without separate approval. CFR/self-play and
offline-analysis milestones remain unchanged.


## Historical V0.3B planning gate (superseded by V0.3C approval below)

ADR 0005 is approved for PP-owned heads-up rules, legality, transitions, accounting
and observations. See [alpha.2 release notes](release-notes-v0.3b.md) and the
[official release](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.3.0-alpha.2).
Preserve schema-2 composition, schema-1 snapshots and nlhe-cash-v1. Full PokerKit
simulator adoption remains unapproved; evaluation adapter is unchanged.

At alpha.2 publication, proposed V0.3C scope was main/side-pot construction from contribution layers; exclude folded
players from eligibility; reconcile unmatched returns; determine winners through
HandEvaluator; split pots and allocate multiple odd chips; produce a final settlement
ledger with exactly conserved integer payouts. Require independent mathematical/rule
fixtures and integration with the existing heads-up betting engine. General multiway
contribution-layer settlement may be validated independently; that would not establish
executable multiway betting. No V0.3C implementation is authorized by publication.

V0.3E must evaluate the necessity of [recorded betting optimizations](future-optimizations.md),
including history-audit boundaries, structural sharing, repeated branching and large-tree
memory. No optimizations are implemented during release preparation.


## V0.3C completed — alpha.3 prerelease

[ADR 0006](decisions/0006-settlement-accounting.md) defines immutable net-escrow
settlement with contribution-layer eligibility, new refunds, independent pot winners,
integer split/odd-chip awards and separate final balances. General 2–9-player math
is implemented independently of executable multiway betting. Integration accepts
validated terminal heads-up BettingState only; schema 1/2 contracts are unchanged.
Earlier refunds are provenance, not new escrow. Imported postflop prior history is
still trusted; covered gross wagers are not a complete whole-hand refund ledger.

[Validation](validation-v0.3c.md) distinguishes abstract reference cases, reachable
heads-up fold trees and manually prepared river integration. No full reachability,
automatic progression, full system replay, strategy or training authorization.
Final technical/publication approval is granted; alpha.3 uses Python 0.3.0a3.
At alpha.3 publication V0.3D required separate approval; it is now completed below.
Future V0.3E must evaluate
existing evaluator/history-audit candidates; this milestone does not optimize them.


## Proposed V0.3D requirements — planning only

V0.3C is completed; [ADR 0006](decisions/0006-settlement-accounting.md) is approved.
The [official alpha.3 prerelease](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.3.0-alpha.3)
records final release commit, release-preparation PR and verified main/tag CI.
Historical requirements recorded at alpha.3 publication; the approved V0.3D
outcome below resolves these within heads-up scope, excluding mutable external
bankroll application:

- Complete immutable hand lifecycle; automatic preflop/flop/turn/river progression.
- Explicit correct burn/community-card consumption and automatic all-in runouts.
- Automatic terminal settlement; unique hand identities and once-only application
  records before mutable external bankroll integration.
- Complete cross-street refund provenance, with public completeness indication
  where applicable; no double credit of previously returned chips.
- Full public betting and privileged system-event histories, with explicit separation
  between player-visible history and privileged replay artifacts.
- Deterministic replay from explicit initial deck/configuration and validated events;
  private RNG ownership for seeded initialization, no ambient RNG workaround.
- Normal full-hand execution without trusted externally prepared postflop origins.
- Immutable branching/sibling isolation and correct observations at every transition.
- Selected sanitized policy-facing error records, never raw privileged Python
  exceptions or evaluator exception chains. Current settlement suppresses displayed
  chaining, but Python internal exception context may still exist.

This historical list remains a record of the design gate; it is not a training-
readiness claim. No algorithm change or optimization is introduced during alpha.4 publication.


## V0.3D completed — alpha.4 prerelease

[ADR0007](decisions/0007-full-hand-replay.md) implements the previously proposed
requirements within heads-up scope: full immutable progression/runout/settlement,
caller-owned identities, complete refunds, public/private events, bound requests,
selected safe errors and bounded deterministic replay. See [lifecycle](lifecycle-v1.md),
[replay format](replay-format-v1.md) and [validation](validation-v0.3d.md).
Normal execution no longer depends on trusted caller postflop origins; the standalone
lower-level import boundary remains available without a full-hand provenance claim.

Final technical/publication approval covers PR #15 head 7c69a04, merged as 57d0553.
Python 0.3.0a4 and approved alpha.4 publication use a separate validated release PR.
[Release notes](release-notes-v0.3d.md) retain publication evidence.
Preserve all eight historical tags/versions/evidence.
At alpha.4 publication V0.3E/0.4 remained gated. Separate V0.3E authorization now
covers the outcome below; V0.4 remains gated. V0.3E must independently review information sets,
full replay compatibility/resource limits, caller identity/application requirements,
large-tree/retained-history memory and sustained workloads. It must assess historical
evaluator/betting audit costs plus this layer's quadratic-per-call/potentially cubic-
path audits before any training-readiness claim. Optimizations/training require their
own authorization; measured complete-hand throughput is not strategic performance.

## V0.3E proposed readiness checklist — planning only

These historical alpha.4 planning priorities preceded separate V0.3E authorization;
the investigated outcome is recorded below. They must
establish workload-specific performance targets, memory limits, correctness criteria
and unresolved blockers before any consolidated V0.3.0 release or readiness claim.

- Investigate a separately validated trusted internal transition path, incremental
  validation/bindings, shared histories and bounded replay materialization. Preserve
  fully audited execution as the reference and external/untrusted boundary. Immutable
  caller-constructed FullHand objects are not automatically trusted. Do not simply
  disable checks. Independently establish equivalence of legality, transitions,
  cards, refunds, observations, errors, payouts and replay.
- Profile representative complete-hand and branching workloads before selecting any
  HandEvaluator optimization. Determine whether historical ~95% evaluator cost still
  applies per workload. Preserve independent seven-card validation, all 7,462 values,
  exhaustive five-card validation and deterministic representative-card semantics.
- Specify a legitimate observation-based information-set contract with perfect recall
  for the selected game representation. Operational hand IDs, branch labels,
  revisions and replay metadata are not automatically strategic information sets;
  strategically equivalent independent hands must not differ solely by operational IDs.
  No CFR or strategic policies are authorized.
- Plan bounded large-tree, sibling-branch, long-history, concurrent-independent-hand,
  replay-budget, retained-state and actual process RSS experiments. Check private RNG
  ownership and deterministic evaluator compatibility. Measure sustained complete-hand
  and transition throughput with equivalent reference/future optimized workloads.
- Report unresolved limits and measured results without promised speedups or training
  readiness. No V0.3E implementation, optimization or training during alpha.4 publication.


## V0.3E completed — alpha.5 prerelease

The earlier V0.3E planning checklist is now investigated within owner-authorized scope.
[ADR0008](decisions/0008-trusted-execution.md) and [acceptance budgets](acceptance-v0.3e.md)
precede optimization. Engine-owned handles avoid redundant full-hand reconstruction
while preserving all existing street/physical checks and audited reference execution.
No new rule/evaluator, digest/schema change, cache, abstraction or training algorithm.

Equivalent measured targets achieved: checkdown+observations2.443ms, raise after90
2.620ms, sustained393.53hands/s on stated M4 Max workload. Independent10,000-node/
1,000-hand evidence, final-only actual replay, exact information contract, memory/RSS
and bounded concurrent workers are documented in [validation](validation-v0.3e.md).
[Readiness](training-readiness-v0.3e.md): small-game preparation LIMITED, bounded NLHE
LIMITED, large-scale solving/training NOT EVALUATED. Histories and resource limits
remain substantive blockers; simulation throughput is not training throughput.

Final technical/publication approval covers PR #17 head05fbb15 merged as a4034fd
with all six commits preserved. Alpha.5 uses Python0.3.0a5 through a separately
validated release-preparation PR. [Release notes](release-notes-v0.3e.md) retain
post-commit publication evidence. [Consolidation checklist](release-v0.3.0-checklist.md)
now records the separately authorized consolidation review/validation below.
At alpha.5 publication, consolidation still required separate approval; final
technical/publication approval has now been granted for V0.3.0 below.

## V0.3.0 completed — approved regular release

All five V0.3 prereleases remain preserved. Consolidation starts from alpha.5 c3d43df;
PR #19 approved head46107b8 merged as365782c with four commits intact. Final approval
authorizes separate validated Python0.3.0 release preparation, history-preserving
merge, final-main CI, annotated tag, tag CI and regular GitHub release. Production,
rules, contracts, dependencies and historical evidence remain unchanged.

[Original validation](validation-v0.3.0.md), [critical review](review-v0.3.0.md),
[release summary](release-notes-v0.3.0.md), [checklist](release-v0.3.0-checklist.md)
and preserved [alignment inventory](version-alignment-v0.3.0.md) distinguish candidate
measurements from post-commit publication records.838 normal tests, exhaustive hand
ranking, both wheels/source archive and strict typing retain bounded research scope.
A regular pre-1.0 release consolidates the simulator; it does not certify strategy
or production service readiness. LIMITED / NOT EVALUATED assessments stay unchanged.

V0.3F was proposed during consolidation and subsequently authorized separately.
The v0.3.1 release implements the real-engine Play/Spectate/Inspect interface,
bounded mathematics and audited replay using a pinned static Pyodide worker stack.
It adds no strategy, training or executable multiway betting. See
[validation](validation-v0.3f.md), [browser measurements](browser-performance-v0.3f.md)
and [deployment/version approval checklist](playground-local-and-deployment.md).

## V0.3F completed — v0.3.1

PR21 approved be7bdc2 merged as c81438e preserving fourteen commits. Separate
release preparation aligns Python0.3.1 and current build/fixture/docs metadata.
Authoritative core/evaluator and historical reports/benchmarks/replay fixtures
remain unchanged. [Release notes](release-notes-v0.3.1.md) record validation;
[public deployment report](deployment-v0.3.1.md) records owner-approved run48449252100,
exact release hashes and actual public-browser verification. V0.3F is completed,
released, deployed and publicly verified. Further deployment changes require approval.
V0.4 small formally specified imperfect-information games/CFR is next, separately
gated; no algorithm implementation, training, optimization or paid compute now. Readiness stays
LIMITED for bounded research, NOT EVALUATED / NOT READY for large-scale training.


## V0.4A completed — approved v0.4.0-alpha.1 prerelease

Approved base32a1277, feature/v0.4a-game-theoretic-foundation. Proposed ADR0010 was
committed before implementation. The milestone adds no strategy evaluation, CFR, best
response, exploitability, training, NLHE abstraction, optimization or UI. Full Kuhn
structure/payoffs/recall have independent finite evidence, not equilibrium computation.
Published -1/18 first-player value is reserved for later strategy validation.

Independent review passed exact head0d0d8ee; approved PR24 merged asd02ee10 with
all eight incremental commits intact. Separate release-alignment PR updates package
0.4.0a1, alpha baseline compatibility, current reference/version assertions and docs
only. No game or strategic functionality changes. Require eight final-head jobs,
history-preserving merge, four final-main jobs, annotatedv0.4.0-alpha.1 and four tag
jobs before prerelease publication. [Release validation](release-validation-v0.4a.md)
and the official release retain post-commit publication evidence.

Publicv0.3.1/source2f9666f remains deployed and is the latest regular release.
V0.4B, registry publication and deployment changes are not authorized. Historical
readiness stays LIMITED for bounded research, NOT EVALUATED / NOT READY for large-
scale solving/training. Paid expenditure remains $0 CAD.


## V0.4B candidate gate

Owner authorizes feature/v0.4b-strategy-evaluation development/validation/push/PR,
not merge, release preparation/tag/publication, deployment or V0.4C. Specification
and proposed ADR0011 committed first. Exact bounded evaluation is implemented;
1,094 local normal tests and retained exhaustive2598960/7462 pass. See
[validation](validation-v0.4b.md) for independent64-policy enumeration/player,
five fixtures,640 values, measurements and unchanged simulator/readiness limits.
Package remains0.4.0a1; proposed next prereleasealpha.2/Python0.4.0a2 is not published.
No CFR/training/optimization/NLHE strategy/browser changes. Stop after all eight
final-head CI jobs for independent review. Paid expenditure $0 CAD.
