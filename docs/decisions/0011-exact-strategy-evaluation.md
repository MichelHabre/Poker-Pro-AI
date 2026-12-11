# ADR 0011 — Exact behavioral profile evaluation

Status: proposed V0.4B candidate; numbering0011 is unused. Owner authorizes
implementation/validation/branch push/PR, not merge or release.

Use a standard-library-only `core.strategy_evaluation` module on the existing
V0.4A validated histories. Bind immutable complete behavioral profiles to the
validated partition. Use exact reach factors and terminal sums. Resolve responder
information sets in reverse own-decision order using counterfactual reach and
continuation values without duplicate prefix factors. Return selected deterministic
policies separately from privileged diagnostics. Re-evaluate each policy from root.

Kuhn fixtures and a direct wager-ledger exhaustive64-strategy oracle live in
research; neither NLHE nor browser layers consume these APIs. Avoid an external
solver dependency and avoid clairvoyant history-wise maximization. Repeated bounded
continuation passes favor transparent correctness over premature optimization.

[Specification, equations, references and acceptance](../strategy-evaluation-v1.md)
are committed before code. Exact rational arithmetic costs and retained full-history
memory limit scalability. Budgets are not protection against hostile callbacks.
Kuhn evidence cannot establish NLHE strength or large-scale solving readiness.
Preserve package0.4.0a1, all13 historical tags/12 releases, v0.3.1 deployment and
all previous reports. Proposed future alpha.2/Python0.4.0a2 is not authorized now.
