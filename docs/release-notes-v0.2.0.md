# v0.2.0 — Mathematical Foundation

A regular GitHub release, **not a prerelease**, with Python package version
**0.2.0**. PP remains a pre-1.0 research project under active development. Final
technical/publication approval followed independent review and successful final-head
CI. No trained strategy, professional-level strategic performance or GTO convergence
has been established. No PyPI publication or V0.3 work is authorized.

## Consolidated mathematical foundation

- **V0.2A — Cards, Decks and Hand Evaluation:** immutable 52-card encoding,
  parsing/duplicate rejection, deterministic decks, 1,326 starting combinations
  and 169 classes, five/seven-card comparisons and best-five selection.
- **V0.2B — Probability and Equity Intelligence:** rational combinatorics and
  hypergeometric probabilities, board runouts, static weighted ranges, independent
  priors jointly conditioned on legal disjoint holdings, exact/Monte Carlo
  common-pot equity, fractional multiway ties, budgets and sampling uncertainty.
- **V0.2C — Expected Value and Decision Mathematics:** exact discrete mean/variance,
  current-decision chip accounting with sunk costs, terminal call/bet/check,
  pot odds/break-even equity, pairwise stack metrics, sensitivity/indifference,
  precomputed equity provenance and affine sampling uncertainty propagation.

Core is standard-library-only, with optional pinned PokerKit 0.7.8 behind an
injected HandEvaluator port. No new mathematical functionality, production change,
optimization or public-contract/dependency change is introduced by consolidation.

## Validation

The consolidated release has **305 normal tests**: all 297 original cases plus eight independently
checked cross-module cases, passing on **Python 3.11, 3.12 and 3.13**. Strict typing
covers 16 production modules and five research/validation scripts. Dependency
consistency and core-only isolation are checked.

Retained exhaustive validation covers every **2,598,960 five-card hand**, exact
category counts and complete ordering of **7,462** comparison values. Independent
sampled seven-card/suit transformations, exact/MC equity, joint range sampling,
mathematical EV references, fractional ties, uncertainty and incomplete calculations
remain covered. New integrations traverse blockers/decks -> ranges -> evaluators ->
equity -> net cashflows through PokerKit and an independent test-only evaluator.
No confirmed production defect was found; a source-archive reproducibility gap was
corrected by including reference tests, reports, scripts and notices in MANIFEST.in.

Wheel/source builds and isolated installations are validated locally, without PyPI
publication or project license selection. See the [consolidated report](validation-v0.2.0.md)
for exact interpreter results, packaging checks and the compatibility review.

## Historical performance, not strategic strength

Preserved measured workload results on the documented macOS arm64 / CPython 3.12.16
setup (M4 Max / 36 GiB explicitly recorded for V0.2B/C):

| Workload | Historical measurement |
| --- | --- |
| Five / seven-card adapter | 6.37 / 96.27 µs per hand, median five batch means |
| Exact unknown-opponent river, 990 outcomes | 0.210411 s, single warm request |
| 100k MC heads-up / multiway equity | 20.973482 / 31.519730 s, single warm batches |
| Terminal call / hypothetical bet | 2.479638 / 7.179917 µs, median five batch means |
| 101-point sensitivity | 183.104160 µs per grid, median five batch means |
| Precomputed exact / estimated equity integration | 8.918529 / 13.613104 µs, median five batch means |

**Precomputed integration excludes equity computation.** Detailed operation counts,
warmup, memory/cold/profile boundaries, raw timings and source hashes remain in
original reports/artifacts. No new benchmark was run or speedup claimed. The
historical **~95% hand-evaluator bottleneck** persists and **full decision latency
is unestablished**. No strategic strength, professional performance, GTO convergence
or trained intelligence is demonstrated.

## Known limitations

Assumption-dependent terminal models; no complete betting simulator, side-pot or
unequal-contribution payouts; no learned opponent behavior/trained strategy;
unmeasured behavioral uncertainty; approximate float uncertainty reporting;
sampled seven-card validation; enumeration/sampling/large-rational scalability
limits; no cross-version RNG guarantee; undecided project license. Existing
nonblocking Node.js action deprecation warnings remain; no workflow dependency
upgrade is bundled. V0.3 requires separate approval.

## Preserved development history and evidence

- [V0.2A prerelease](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.2.0-alpha.1),
  [implementation PR #1](https://github.com/MichelHabre/Poker-Pro-AI/pull/1),
  [release preparation #2](https://github.com/MichelHabre/Poker-Pro-AI/pull/2),
  [validation](validation-v0.2a.md), [review](review-v0.2a.md),
  [raw evaluator measurements](benchmarks/v0.2a-macos-python312.json).
- [V0.2B prerelease](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.2.0-alpha.2),
  [implementation PR #3](https://github.com/MichelHabre/Poker-Pro-AI/pull/3),
  [release preparation #4](https://github.com/MichelHabre/Poker-Pro-AI/pull/4),
  [validation](validation-v0.2b.md), [raw equity workloads](benchmarks/v0.2b-macos-python312.json),
  [calibration](benchmarks/v0.2b-calibration-python312.json).
- [V0.2C prerelease](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.2.0-alpha.3),
  [implementation PR #5](https://github.com/MichelHabre/Poker-Pro-AI/pull/5),
  [release preparation #6](https://github.com/MichelHabre/Poker-Pro-AI/pull/6),
  [validation](validation-v0.2c.md), [raw mathematical workloads](benchmarks/v0.2c-macos-python312.json),
  [alpha.3 main CI](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/47944766130),
  [alpha.3 tag CI](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/47945148344).
- Consolidated [validation/integration review](validation-v0.2.0.md),
  [checklist](release-v0.2.0-checklist.md), [architecture](architecture.md),
  [roadmap](roadmap.md), [changelog](../CHANGELOG.md). Approved consolidation [PR #7](https://github.com/MichelHabre/Poker-Pro-AI/pull/7) and
  [final-head checks](https://github.com/MichelHabre/Poker-Pro-AI/pull/7/checks) retain
  exact CI run links/results in the PR follow-up. PR #7 merged as
  `d51f4d29818dd17fe998e964d15bcfb6d473d71d`, preserving all four commits. The
  [official regular-release record](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.2.0)
  supplies final documentation PR, release commit, final-main and published-tag CI links.

All three prereleases and earlier v0.1.0 tag, commits, PR records, derivations,
references and raw artifacts remain intact. Publication uses history-preserving merge
commits and an immutable annotated semantic tag, without squash/rebase/force-push.
**Total paid-service expenditure: $0.**
