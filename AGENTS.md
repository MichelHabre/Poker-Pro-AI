# Permanent engineering instructions

## Scope and integrity
- V0.3A received final technical/publication approval at PR #9 head
  178298fa1d27049b263d601092617290dd6d8886. Merge c0378bf preserves all six
  implementation commits. Authorization covers a separately validated release PR,
  history-preserving merge, final-main CI, annotated v0.3.0-alpha.1, tag CI and
  official prerelease. Do not introduce production functionality/optimizations.
- Release metadata is Python 0.3.0a1 / Git v0.3.0-alpha.1. Preserve all five previous
  published tags and every historical commit/report/reference/raw artifact.
- ADR 0004's gated hybrid is owner-approved for further investigation ONLY.
  PP owns rules, contracts, observations, accounting and reproducibility. PokerKit
  is approved for hand evaluation only, not complete production simulation.
- Production adoption must independently resolve short-BB bring-in, multiple odd
  chips, global RNG/concurrency, stable seats/players, action amounts, state/history,
  atomic rejection, hidden information, deterministic replay and branching/training
  suitability. Never silently change PP rules or call production monkeypatching /
  global RNG save/restore concurrency-safe. If a clean adapter fails, investigate
  an alternative provider or a narrowly justified independent simulator.
- No implementation of adoption resolutions is authorized during publication.
- V0.3B betting, V0.3C pots/payouts, V0.3D complete simulation/replay,
  V0.3E training-readiness validation and consolidated V0.3.0 need separate approval.
  Do not implement a complete simulator, legal-action generator or settlement in
  V0.3A. No strategy, training, neural networks, websites, APIs or paid services.
- Core stays stdlib-only. No PokerKit simulator is adopted in production by this
  feasibility study. Any future adoption requires review of ADR 0004 and its gates.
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
