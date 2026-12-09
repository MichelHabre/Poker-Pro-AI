# Permanent engineering instructions

## Scope and integrity
- V0.3E development is authorized on feature/v0.3e-simulator-readiness from
  released alpha.4 82d27f2. Preserve nine historical annotated tags/releases,
  reports, mathematical references, raw artifacts and durable replay fixtures.
  Profile/reproduce baselines before optimization; specify ADR/acceptance criteria
  first. Keep HandEngine fully audited as reference/untrusted boundary. Trusted
  internal execution must reuse rules, preserve semantic equivalence and never
  privilege caller-constructed/replaced states merely for being immutable.
  No public skip_validation, global trust registry, hidden counter or unbounded cache.
  Retain exact nlhe-cash-v1, binding/event/replay semantics, deterministic evaluation,
  independent/exhaustive validation, strict typing and both installed-wheel modes.
  Experiments follow docs/acceptance-v0.3e.md budgets. Version stays0.3.0a4.
  Preserve HandEngine audit as reference; TrustedHandEngine handles carry owner
  provenance only through supported issuance/actual replay. Exact decision keys
  exclude operational IDs and hidden data. No training-readiness generalization
  from simulation throughput. Proposed V0.3F follows consolidation and separate approval.
  Commit incrementally, push and publish a validated PR. No merge/version bump/tag/
  release until final approval. No training/strategy, multiway betting, new variant,
  interface/API, deployment, paid service, consolidated V0.3.0, V0.3F or V0.4.
- Follow ADR0007: no hidden-derived public identifiers, no raw exceptions in policy
  results, no trusted imported postflop origins in normal execution. Replay recomputes
  evidence and requires explicit private deck; seed alone is insufficient.
- ADR 0006 is approved: PP owns 2–9-player settlement mathematics; HandEvaluator
  remains the evaluation boundary. Complete executable orchestration is heads-up only (ADR 0007).
  Settlement schema 1 composes game schema 1/betting schema 2; absolute balances
  remain separate, old refunds are provenance only, never additive payout commands.
  Preserve selected winner exposure and all nlhe-cash-v1 conventions.
- Future policy-facing boundaries must return selected safe error records, never
  raw privileged Python exceptions/evaluator exception chains. Displayed chaining
  is suppressed today, but internal exception context may remain. Full-hand public boundaries now return safe enums and provenance completeness.
  Caller-owned hand identities exist; mutable external application ledgers remain out of scope.
- ADR 0005 is approved for PP-owned heads-up betting rules, legality, transitions,
  accounting and observations; preserve bounded source/fixture selection evidence.
  PokerKit remains evaluation and research comparison only; no full production
  simulator adoption, monkeypatch, ambient RNG save/restore or private-state mutation.
- Preserve nlhe-cash-v1 semantics. Runtime is heads-up only; 2–9-seat contracts and
  multiway rule fixtures do not imply executable multiway games. Keep schema-1
  snapshots compatible through explicit schema-2 betting composition.
- V0.3C general 2–9-player settlement mathematics does not authorize multiway
  betting. V0.3D heads-up progression/replay is authorized; V0.3E optimization/readiness work is now authorized.
  No strategy, CFR, training, neural networks,
  websites or APIs now. Follow ADR 0006 net-escrow accounting; never credit old
  refunds twice or force final balances into pre-settlement snapshots.
- Policy observations must be immutable selected public fields plus own cards,
  never omniscient references, hidden hands/deck/burns/RNG/seed/debug payloads.
- All snapshots are post-hole-deal/pre-settlement; escrow is not an eligible pot.
  V0.3A validates structure/accounting, not historical reachability or action legality.
- Use free local tools; justify every new dependency. No paid services.
- Interactive deployments require authorization from the environment owner.
- Never fabricate probabilities, strategic strength, convergence, or benchmarks.
  Distinguish hypotheses, upstream claims, measured results, and unknowns.

## Architecture
- Use `src/poker_pro_ai` and keep the core independent of UI, API, adapters,
  training, network access, filesystem operations, and third-party poker types.
- Dependencies: interfaces -> api; api -> core/adapters; training -> core/adapters;
  adapters -> core; core -> standard library only. No reverse imports or cycles.
- Keep package initializers free of execution, I/O, and dependency re-exports.
- Put simulator integration behind an adapter. Do not rebuild poker functionality
  already supplied by a validated library without a documented reason.
- Design versioned typed input/output contracts before implementing adapters.
  Pass only player-visible information to policies; keep omniscient state separate.
- Represent chip amounts as integers in a declared unit; never binary floats.
  Distinguish incremental bets from total-to raise amounts explicitly.
- Inject randomness; do not mutate global RNG state. Persist seeds, configurations,
  dependency versions, source revision, and input hashes for experiments.

## Code and validation
- Python >=3.11, type hints on public functions, strict mypy, clear docstrings.
- Prefer small pure functions, explicit validation and descriptive exceptions.
- Test all critical mathematics and game rules with independently derived examples,
  exact/enumerated references where feasible, edge cases and invariants.
- Cover chip conservation, legal actions, side pots, all-ins, split pots, raise
  reopening, terminal outcomes and hidden-information isolation when implemented.
- For stochastic claims report sample counts, estimator, seed and uncertainty;
  a seed alone does not establish statistical validity or cross-version replay.
- Use pytest; run `python -m pytest` and `python -m mypy` after code changes.
  Report executed commands, outcomes, limitations and skipped checks honestly.
- Update relevant docs and decision records when architecture changes. Do not
  commit secrets, private hands, unlicensed papers/data, or large generated outputs.
- Preserve user changes. Do not publish, push, or select a project license implicitly.

## Permanent GitHub milestone workflow
- Preserve every major milestone and development submilestone on GitHub. Use a
  dedicated descriptive feature branch; never develop directly on main.
- Make descriptive incremental commits. Push only within the user's authorized
  publication scope and open a GitHub pull request targeting main when complete.
- Require successful automated CI on the final reviewed revision before merge.
  Investigate failures; never bypass checks or treat older green runs as current.
- Preserve commit history with a merge commit. Do not squash, rebase published
  history, force-push, or delete/modify any previously published version tag.
- Maintain CHANGELOG.md and update README.md and docs/roadmap.md for each milestone.
  Keep proposed, implemented, reviewed, merged and released status distinct.
- After explicit final approval, preserve approved milestones/submilestones with
  annotated semantic version tags and GitHub releases. Release notes must include
  implementation summary, validation results, measured performance/environment and
  known limitations. Mark prereleases appropriately; never invent results.
- Never merge, create/publish a version tag or release, or advance to the next
  milestone without the applicable explicit approval. PR publication alone does
  not authorize these later actions. See docs/github-workflow.md.
- Preserve V0.2B release e24894f, all earlier tags, reports and benchmark artifacts.
  Approved V0.2C head 390f046 passed all six branch/PR checks; preserve all five
  incremental commits. Require successful final-main CI before tagging, then
  Python 3.11–3.13 tag CI before publishing the approved prerelease.
- V0.2C net chip changes use the current decision point; previously committed
  chips are sunk. Chip inputs are integers; rational EVs may be fractional.
  Reject malformed probability mass instead of normalizing it. Terminal call/bet
  models require explicit assumptions; called equity is conditional on calling,
  check-to-showdown EV is not assumed zero, and no responses are inferred.
- Preserve fractional pot shares, source method/completion/assumptions and affine
  sampling uncertainty. Reject incomplete equity by default; do not treat common-
  pot equity as unequal-contribution/side-pot payouts or behavioral certainty.
- Record future optimization candidates without implementing them during release
  preparation. See docs/future-optimizations.md; preserve validated mathematics.
- Equity is expected fractional share of one common pot, excluding rake and side
  pots. Condition independent range priors jointly on disjoint legal holdings;
  never sequentially renormalize later players and call that the same model.
- Exact requests must fail at configured resource budgets, never silently truncate
  or switch to Monte Carlo. Bound sampling attempts and label partial results.
- Separate draw completion, showdown equity, statistical uncertainty and range-model
  uncertainty. No strategic/EV action optimization belongs in V0.2B.
