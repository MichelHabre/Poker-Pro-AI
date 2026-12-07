# Permanent engineering instructions

## Scope and integrity
- Work only within the approved milestone. V0.2A/B/C are published in separate
  alpha.1/alpha.2/alpha.3 prereleases. Consolidated V0.2.0 candidate development,
  full regression, integration review, packaging, documentation, branch/PR push
  and remote CI are authorized on release/v0.2.0-mathematical-foundation.
- Prepare package version 0.2.0 and proposed regular-release notes; stop before
  merging, tagging or publication until separate final approval. No new mathematics
  or optimization belongs to consolidation. If a confirmed production defect is
  found, document impact and report its correction before proceeding to publication.
- Preserve all historical tags/reports/artifacts. Follow the consolidation checklist
  in docs/release-v0.2.0-checklist.md; it does not authorize final publication.
- V0.3, full betting/payout simulation, strategy selection/optimization, behavioral
  prediction, training, neural networks, websites and APIs remain unauthorized.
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
