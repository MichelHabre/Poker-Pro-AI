# Permanent engineering instructions

## Scope and integrity
- Current authorization: final V0.4A publication, superseding earlier candidate-only
  gates solely for this release. Approved PR24 head0d0d8ee merged asd02ee10 with
  all eight commits preserved. Separate release-alignment PR may change only
  Python0.4.0a1 metadata/assertions/smoke checks, alpha build-test compatibility,
  current generated native reference and documentation. No domain/refactor/optimization.
  Require eight successful exact-head jobs before its history-preserving merge,
  four successful final-main jobs before annotatedv0.4.0-alpha.1, then four tag jobs
  before official prerelease. This final approval authorizes those steps; no registry
  publication, deployment, protection change or V0.4B. Preserve all12 historical tags/
  11 releases and deployedv0.3.1/source2f9666f; alpha.1 adds its own immutable record.
  Follow accepted ADR0010. Generic exact finite-game contracts/traversal belong in
  core; concrete Kuhn/reference in research -> core only. No strategy utility,
  best response, exploitability, CFR, self-play, training or NLHE abstraction.
  Count histories separately; current-path cycles only; retain zero-weight chance
  edges and exact nonnegative unique sum1 mass. Explicit budget/partition/recall
  failures; independent reference rules/payoffs/recall. Never pass privileged Kuhn
  states/tree records to selected-player boundaries. See docs/validation-v0.4a.md
  and docs/release-validation-v0.4a.md. Paid expenditure $0 CAD.
- V0.3F Visual Simulator Playground development/local validation/PR publication is
  completed as v0.3.1, Python0.3.1, from v0.3.0/e76610d. Final approval covers
  PR21 approved be7bdc2 merge c81438e, separate validated release preparation,
  history-preserving merge, annotated tag and regular GitHub release. No PyPI publication.
  Follow ADR0009/acceptance/protocol. Retain selected-boundary/native-WASM tests,
  browser CI, frontend generation/context ownership across every async continuation,
  explicit discarded-state clearing and context-bound math/research output. Normal
  builds must use clean staged inventory and required read-only reviewed locks.
  See docs/review-corrections-v0.3f.md. Retain bounded resources and same-origin dependency integrity/notices.
  See docs/playground-local-and-deployment.md for version-alignment evidence and owner deployment handoff. Trial actual Pyodide/PokerKit first; no JS poker
  rules or evaluator replacement. Add optional boundary/UI outside unchanged core.
  Play/Spectate/Inspect, selected observations, scripted demos (never strategies),
  bounded math and actual replay. All chips simulated; explicit research view.
  Preserve twelve annotated tags/eleven releases, historical reports/fixtures/artifacts.
  Owner-authorized public deployment of v0.3.1/2f9666f via run48449252100 is complete
  and independently verified; see docs/deployment-v0.3.1.md. That task permitted
  historical public verification and documentation closure, since completed.
  Preserve deployed assets, package0.3.1, tag/release and actual owner-review/tag
  protections. No redeploy, Pages/account/protection change, new version/tag/release
  or documentation merge without applicable separate approval. No V0.4/CFR/training/
  real-money/live integration. Record observed UI limitations; do not fix the website
  under documentation-only authorization.
  No paid services. V0.3.0 publication is complete; engine correctness stays authoritative.
  HandEngine remains the fully audited reference/untrusted boundary; TrustedHandEngine
  handles inherit engine-owned provenance through supported issuance/actual replay.
  Never trust arbitrary FullHand values merely for immutability. Keep all existing
  betting/physical/chip/settlement checks and shared authoritative lifecycle/rules.
  No unrestricted public skip-validation, global trust registry or unbounded cache.
  Preserve nlhe-cash-v1, heads-up execution, general2–9-player settlement math,
  bindings/event numbering/replay schema/canonical best-five semantics and optional
  PokerKit evaluation/research role. No production PokerKit simulator adoption.
  Supported ownership is not a hostile-Python sandbox; replay consistency is not
  authentication. Actual final-only replay and existing all-state replay have distinct
  output-retention contracts and require full compatible evaluation/evidence checks.
  DecisionInformation1 is approved for exact research preparation with conditional
  recall assumptions, operational identity independence and hidden-data exclusion;
  no machine-checked full-game proof, abstraction or game-theoretic framework claim.
  Readiness stays LIMITED for small-game preparation and bounded heads-up research;
  large-scale solving/training NOT EVALUATED / NOT READY. Simulation throughput is
  not training throughput or established strategic decision latency.
  Browser playground is publicly deployed/verified at
  https://michelhabre.github.io/Poker-Pro-AI/. V0.4 is the next separately gated
  small-game/CFR research milestone. No strategic/training/multiway engine changes.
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
  betting. V0.3D heads-up progression/replay is authorized; V0.3E is completed; no further optimization is authorized in publication.
  No strategy, CFR, training, neural networks,
  new public services now; only the released, owner-authorized static playground. Follow ADR 0006 net-escrow accounting; never credit old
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
  adapters -> core; research -> core; core -> standard library only. No reverse imports or cycles.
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
- Version alignment includes package metadata, installed assertions, CI wheel glob,
  both smoke modes and both standalone distribution-verifier smoke calls, current
  native/browser generator output and build-regression baseline/temporary/restoration
  compatibility. Preserve historical fixtures/locks/inventories. Verify prerelease
  status and latest regular release independently; alpha publication never implies deployment.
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
