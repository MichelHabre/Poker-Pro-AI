# Proposed roadmap

V0.1 and all three initial mathematical submilestones are complete:
V0.2A cards/decks/evaluation (v0.2.0-alpha.1), V0.2B probability/equity
(v0.2.0-alpha.2), V0.2C expected value/decision mathematics (v0.2.0-alpha.3,
Python 0.2.0a3). Their separate prereleases remain preserved. Consolidated
v0.2.0 Mathematical Foundation is the approved regular release (Python 0.2.0),
remaining pre-1.0 research. Only V0.3A is authorized; later submilestones require separate approval. No dates/strength are promised.

| Milestone | Proposed scope | Exit evidence |
| --- | --- | --- |
| V0.1 | Repository, package boundaries, tooling, research and dependency review | Installed-package architecture tests and strict typing pass; limitations recorded |
| V0.2A | Standard cards/decks and five/seven-card hand evaluation behind a library-neutral port | Exhaustive five-card distribution and independent ranking checks, sampled seven-card reference checks, reproducibility and measured benchmarks; completed formal review, exact validation and remote CI; approved prerelease v0.2.0-alpha.1 |
| V0.2B | Probability and showdown equity, exact/Monte Carlo, weighted static ranges | Exact mathematical fixtures, independent enumeration, conditioned joint sampling, uncertainty/calibration, resource caps and measured performance; final approval granted, PR #3 merged preserving all four commits; approved prerelease v0.2.0-alpha.2 |
| V0.2C (completed) | Expected value and decision mathematics | Exact distributions, terminal pot models, pairwise metrics, source-preserving equity uncertainty, independent references and measured workloads; approved PR #5 merged preserving five commits; approved prerelease v0.2.0-alpha.3 |
| v0.2.0 (completed, regular release) | Consolidate mathematical foundation without new functionality | Full regression on 3.11–3.13, independent cross-module review, wheel/source installation, fingerprint/documentation compatibility and final-head PR CI; final approval and history-preserving PR #7 merge; publication evidence in release record |
| V0.3A (development, awaiting review) | Game-state architecture and simulator feasibility | Immutable contracts, formal cash rules, hidden-information projection, bounded independently derived fixtures, measured prototypes; proposed adoption ADR, no production simulator |
| V0.3B (approval required) | Betting mechanics | Reviewed provider choice; legal actions, per-player reopening, short blinds, chip-conserving atomic betting transitions |
| V0.3C (approval required) | Pot construction and payouts | Main/side-pot eligibility, unmatched returns, ties, multi-odd-chip convention, conservation and independent reference checks |
| V0.3D (approval required) | Complete simulation and deterministic replay | Explicit/private RNG control, full system/deal/action history, round transitions, immutable branching and observation isolation |
| V0.3E (approval required) | Simulator validation and training readiness | Cross-module independent validation, bounded memory/throughput and information-set review; no training authorization implied |
| V0.3.0 (approval required) | Consolidated simulator release | Full regression, compatibility, evidence preservation and separately approved publication |
| V0.4 | CFR on a small formally specified imperfect-information game | Written regret equations, information sets, independently checked game values and convergence diagnostics |
| V0.5 | Bounded NLHE abstraction and local self-play experiments | Documented abstraction error, resource limits, held-out evaluation; no claim of full-game equilibrium |
| V0.6 | Offline hand-analysis API and authorized training client | Versioned serialization, validation, integration tests and authorization constraints |
| Later research | Scalable solving and possibly machine learning | Separate approval, dataset rights, reproducible baselines and compute feasibility |

V0.3A selects heads-up-first standard cash NLHE, zero rake, integer units and a
100-BB default in [rules v1](game-rules-v1.md); 2–9 seat contracts do not execute
multiway play. Open decisions: production simulator adoption, global RNG isolation,
short-blind/odd-chip rule mapping, action abstractions, evaluation metrics, project
license and realistic zero-budget compute limits. Resolve relevant questions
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
d51f4d2 with all four commits preserved. V0.3A contracts and feasibility research are now authorized; later scopes remain gated.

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


## V0.3A review gate

[ADR 0004](decisions/0004-simulator-feasibility.md) recommends investigating a PP-
owned contract/observation layer with a gated optional PokerKit simulator adapter.
No production simulator adoption occurs in V0.3A. Short-BB nominal bring-in and
multi-odd-chip mismatches must be resolved explicitly, with no silent rule changes.
Current package version stays 0.2.0; intended reviewed prerelease is
v0.3.0-alpha.1 / Python 0.3.0a1 after owner approval. Preserve subsequent V0.4 CFR,
V0.5 bounded self-play and V0.6 offline-analysis milestones without advancing them.
