# Proposed roadmap

V0.1, V0.2A and V0.2B are completed. V0.2B is the v0.2.0-alpha.2 prerelease
(Python 0.2.0a2) for probability and showdown equity, built on V0.2A cards, decks
and hand evaluation. V0.2C implementation/review/PR is authorized; merge/release and V0.3 require approval;
there are no delivery dates or promised strength levels.

| Milestone | Proposed scope | Exit evidence |
| --- | --- | --- |
| V0.1 | Repository, package boundaries, tooling, research and dependency review | Installed-package architecture tests and strict typing pass; limitations recorded |
| V0.2A | Standard cards/decks and five/seven-card hand evaluation behind a library-neutral port | Exhaustive five-card distribution and independent ranking checks, sampled seven-card reference checks, reproducibility and measured benchmarks; completed formal review, exact validation and remote CI; approved prerelease v0.2.0-alpha.1 |
| V0.2B | Probability and showdown equity, exact/Monte Carlo, weighted static ranges | Exact mathematical fixtures, independent enumeration, conditioned joint sampling, uncertainty/calibration, resource caps and measured performance; final approval granted, PR #3 merged preserving all four commits; approved prerelease v0.2.0-alpha.2 |
| V0.2C (implemented, pending final approval) | Expected value and decision mathematics | Exact distributions, terminal pot models, pairwise metrics, source-preserving equity uncertainty, independent references and measured workloads; final-head PR CI required before owner review |
| V0.3 (proposed) | Simulator and typed game-state/action contracts | Independently checked betting/payout fixtures, deterministic replay, hidden-information isolation and simulator adoption decision |
| V0.4 | CFR on a small formally specified imperfect-information game | Written regret equations, information sets, independently checked game values and convergence diagnostics |
| V0.5 | Bounded NLHE abstraction and local self-play experiments | Documented abstraction error, resource limits, held-out evaluation; no claim of full-game equilibrium |
| V0.6 | Offline hand-analysis API and authorized training client | Versioned serialization, validation, integration tests and authorization constraints |
| Later research | Scalable solving and possibly machine learning | Separate approval, dataset rights, reproducible baselines and compute feasibility |

Open decisions: heads-up versus multiway first, cash versus tournament rules, rake,
stack and chip-unit conventions, supported action abstractions, evaluation metrics,
project license and realistic zero-budget compute limits. Resolve relevant questions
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
V0.2C is authorized through implementation, validation, review, feature push, PR and
remote CI only. Intended release after final approval: v0.2.0-alpha.3 / 0.2.0a3.
No V0.3 work, merge or new release tag is authorized.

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
models from future strategies. A later v0.2.0 consolidation requires separate approval.
