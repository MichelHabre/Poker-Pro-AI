# Permanent engineering instructions

## Scope and integrity
- Authorized V0.3C scope: integer contribution-layer pots/refunds, winner selection
  through HandEvaluator, split/odd-chip payouts, immutable final ledger, terminal
  heads-up integration, explicit exposure, independent validation and benchmarks.
  Work on feature/v0.3c-pot-settlement from validated alpha.2 887b182. Keep package
  0.3.0a2; intended alpha.3 / 0.3.0a3 needs final publication approval. Publish PR
  and verify all six final-head CI checks; do not merge/tag/release yet. Preserve
  all seven historical tags, commits and evidence. Do not begin V0.3D.
- ADR 0005 is approved for PP-owned heads-up betting rules, legality, transitions,
  accounting and observations; preserve bounded source/fixture selection evidence.
  PokerKit remains evaluation and research comparison only; no full production
  simulator adoption, monkeypatch, ambient RNG save/restore or private-state mutation.
- Preserve nlhe-cash-v1 semantics. Runtime is heads-up only; 2–9-seat contracts and
  multiway rule fixtures do not imply executable multiway games. Keep schema-1
  snapshots compatible through explicit schema-2 betting composition.
- V0.3C general 2–9-player settlement mathematics does not authorize multiway
  betting. V0.3D complete progression/replay and V0.3E readiness need approval.
  No full simulator/replay serialization, strategy, CFR, training, neural networks,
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
