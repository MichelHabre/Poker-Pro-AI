# Proposed roadmap

V0.1 is released and V0.2A is authorized for cards, decks and hand evaluation.
V0.2B and every later milestone require explicit approval;
there are no delivery dates or promised strength levels.

| Milestone | Proposed scope | Exit evidence |
| --- | --- | --- |
| V0.1 | Repository, package boundaries, tooling, research and dependency review | Installed-package architecture tests and strict typing pass; limitations recorded |
| V0.2A | Standard cards/decks and five/seven-card hand evaluation behind a library-neutral port | Exhaustive five-card distribution and independent ranking checks, sampled seven-card reference checks, reproducibility and measured benchmarks; provisionally approved; formal review PR and final-head CI required before merge/release |
| V0.2B (proposed) | Specify NLHE scope, typed observations/actions, simulator adapter trial | Independently checked betting/payout fixtures, deterministic replay, no hidden-card leakage; separately decide simulator adoption |
| V0.3 | Exact combinatorics on small cases and bounded Monte Carlo equity | Enumeration references, ties/multiway handling, confidence intervals, reproducible seeds |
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
PokerKit evaluation adoption does not approve its full game simulator. Keep the
V0.1 tag and main branch unchanged during review; feature branch/PR publication is authorized, but do not merge or tag/release
without final approval. The intended prerelease is v0.2.0-alpha.1. The package version remains 0.1.0 until a release decision.

Every milestone/submilestone follows the permanent [GitHub workflow](github-workflow.md):
dedicated feature branch, incremental commits, reviewed PR, passing final-head CI,
history-preserving merge after approval, immutable annotated semantic version tag,
GitHub release with validation/measurements/limits, and changelog/README/roadmap updates.
See [CHANGELOG.md](../CHANGELOG.md) and the [V0.2A review](review-v0.2a.md).
