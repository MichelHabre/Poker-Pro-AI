# Proposed roadmap

Only V0.1 is authorized. Each later milestone is a proposal requiring approval;
there are no delivery dates or promised strength levels.

| Milestone | Proposed scope | Exit evidence |
| --- | --- | --- |
| V0.1 | Repository, package boundaries, tooling, research and dependency review | Installed-package architecture tests and strict typing pass; limitations recorded |
| V0.2 | Specify NLHE scope, typed observations/actions, simulator adapter trial | Independently checked rule fixtures, deterministic replay, no hidden-card leakage; adopt/reject PokerKit decision |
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
