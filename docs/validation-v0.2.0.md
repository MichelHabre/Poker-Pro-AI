# V0.2.0 candidate — consolidated mathematical validation

Historical pre-publication snapshot (superseded by the approval follow-up below).
Date: 2026-12-07. Status: consolidation development/validation and PR publication
only, on `release/v0.2.0-mathematical-foundation`. Base: validated alpha.3 commit
`4c1fe83f2a738a83ddd82bdd78673586c5e86380`. Package metadata is **0.2.0**;
Git v0.2.0 is proposed and absent. Final merge/tag/regular-release publication needs
separate approval. This remains a pre-1.0 research project, without strategic AI.
No V0.3, new mathematics or performance optimization is authorized.

## Consolidated scope and compatibility

| Submilestone | Implemented scope | Preserved evidence |
| --- | --- | --- |
| V0.2A | 52 immutable cards, deterministic decks, 1,326 combinations/169 classes, five/seven-card evaluation through a neutral port | [Prerelease](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.2.0-alpha.1), [validation](validation-v0.2a.md), [review](review-v0.2a.md), [ADR](decisions/0001-pokerkit.md) |
| V0.2B | Exact probabilities/runouts, static weighted ranges, joint legal conditioning, exact/MC common-pot equity and uncertainty | [Prerelease](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.2.0-alpha.2), [validation](validation-v0.2b.md), [ADR](decisions/0002-showdown-equity.md) |
| V0.2C | Exact discrete EV/variance, terminal pot models, pairwise metrics, sensitivity/indifference and source-preserving equity valuation | [Prerelease](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.2.0-alpha.3), [validation](validation-v0.2c.md), [ADR](decisions/0003-decision-mathematics.md) |

Production source and public mathematical contracts remain byte-identical to alpha.3.
The only existing-test modification is the installed-version assertion. All 297
previous normal tests remain, with eight added integration cases: **305 normal
checks plus one separately marked exhaustive test**. No dependencies or pins changed;
core uses the standard library; optional evaluation extra remains PokerKit 0.7.8.
PEP 440 version 0.2.0 is regular/non-prerelease metadata, corresponding to proposed
semantic Git tag v0.2.0. This prepares compatibility, not permission to publish.

## Full regression execution

Local environment: macOS 15.7.3 arm64; pytest 8.4.2, mypy 1.18.2, PokerKit 0.7.8.

| Interpreter | Normal suite | Strict production / scripts | Dependency consistency |
| --- | --- | --- | --- |
| CPython 3.11.18 | 305 passed, 1 slow deselected, 10.25 s | 16 / 5 modules passed | Passed (uv pip check) |
| CPython 3.12.16 | 305 passed, 1 slow deselected, 9.91 s | 16 / 5 modules passed | Passed (pip check) |
| CPython 3.13.18 | 305 passed, 1 slow deselected, 10.54 s | 16 / 5 modules passed | Passed (uv pip check) |

Exhaustive five-card test executed separately on all three interpreters:

| Interpreter | Result |
| --- | --- |
| 3.11.18 | One passed, 305 normal tests deselected; 26.74 s |
| 3.12.16 | One passed, 305 normal tests deselected; 24.27 s |
| 3.13.18 | One passed, 305 normal tests deselected; 25.58 s |

Each exhaustive run checks all **2,598,960 physical hands**, independent full rank
keys, every category count and complete ordering of all **7,462** comparison values.
Counts: straight flush 40, quads 624, full house 3,744, flush 5,108, straight 10,200,
trips 54,912, two pair 123,552, pair 1,098,240, high card 1,302,540.

The normal suite retains 10,000 independent sampled seven-card checks and 10,000
suit relabelings; exact/MC equity fixtures; conditioned weighted joint sampling;
expected-value references; fractional ties; moment/interval propagation; explicit
incomplete sampling rejection; invalid inputs and isolated core imports without
site-packages/PokerKit. Seven-card validation is sampled, not exhaustive. Existing
calibration evidence remains the preserved V0.2B 20-seed experiment; it is not
rebranded as a new calibration or a guarantee of interval coverage.

```sh
python -m pip install -r requirements-dev.txt
python -m pip install --no-build-isolation --no-deps -e .
python -m pytest
python -m pytest -m slow -s
python -m mypy
python -m mypy scripts/*.py
python -m pip check
```

Additional local interpreters used existing free temporary environments, with
editable reinstall via uv --no-index --no-deps --no-build-isolation. uv is a local
installation tool, not a project dependency. Timings above are validation durations,
not performance comparisons. Remote CI retains the 3.11/3.12/3.13 matrix, exhaustive
validation on 3.12, all-script typing and a new core-only wheel installation step.
Final-head CI links belong to the consolidation PR and completion report; older
release CI cannot substitute for them.

## Critical cross-module integration review

Reviewed flow: Card/Deck -> WeightedRange -> HandEvaluator -> EquityResult ->
AffineValue/EquityValuation. This is an engineering review using independent
references, not an external certification. No confirmed production defect was
found in this scoped review; production fixes were neither needed nor introduced.

- Card values serialize without suit-based poker tie breaking; known cards remain
  distinct across hero/board/dead/holdings. Deck exclusion/removal uses the same
  physical values and private seeded ordering; the seed is not a crypto guarantee.
- Known-card blocking removes physical holding mass before renormalization. Joint
  opponent support uses independent priors conditioned globally on all holdings
  being disjoint, not sequential player-wise renormalization. The per-range
  normalizers cancel when conditioning the joint product; no prior is silently
  changed to improve acceptance. Runout counts are constant for fixed player count.
- Exact enumeration preserves rational mass; both samplers target the same legal
  joint distribution. No silent exact-to-MC fallback or truncated complete result.
- Tied winner sets produce 1/k shares; shares sum to one. EV consumes that share,
  not outright win or win+tie/2, retaining source identity, method and assumptions.
- Call/bet/check use integer chip units at the current decision. New spending is
  charged once; committed chips are sunk. Common-pot eligibility is an explicit
  assumption, not a side-pot or unequal-contribution payout computation.
- Fixed-coefficient affine uncertainty scales variance by a², mean SE by |a| and
  interval endpoints with order correction. Sampling error does not include
  behavior/range-model error. Partial estimates are rejected unless explicitly
  opted in and remain visibly incomplete; no precision guarantee is fabricated.
- HandEvaluator is injected. Core neither imports PokerKit nor auto-selects a
  backend; independent test classification can traverse the same real pipeline.

Eight integration cases close composition gaps rather than introduce new features:

1. Two evaluator implementations (PokerKit and the test-only independent classifier)
   traverse seeded deck removal, serialization, hero/dead blockers and weighted
   equity -> net EV. Raw weights 1/2/3 plus blocked 5/7 entries yield surviving
   masses 1/6,1/3,1/2, expected share 5/12 and call net value 100/3. Independent
   showdown enumeration and payoff tickets agree; events/shares conserve mass.
2. Both evaluators traverse a turn runout with dead Kc: AA vs KK has 42 wins and
   one loss among 43 rivers, then call net receipts (42*150-50)/43=6250/43.
3. Both sampling modes traverse overlapping multiway ranges on a board-only tie:
   joint support has three legal assignments, every player gets 1/3, a final pot
   of 90 less a new cost of 30 has zero net EV. Nonzero Hoeffding width remains
   despite observed zero variance; attempt-capped partial results are rejected.
4. Both sampling modes traverse a nondegenerate weighted conflict fixture with
   three legal product masses 3/8,1/8,1/8: hero equity 3/5 (not biased 3/4), exact
   net EV 60 for P=120,C=30. Explicit sampled cashflow tickets independently check
   net mean, sample variance and standard error; fixed-seed MC accuracy uses a
   conservative Hoeffding tolerance, not a nominal-normal-coverage assertion.

The reference shares PP card values and best-of-21 definition but not PokerKit or
production equity/model helpers. It is independently structured test evidence, not
wholly independent software or proof of a complete poker strategy.

## Packaging and installation validation

Prepared wheel and source archive locally with setuptools 80.9.0, without PyPI
publication. The first source archive exposed a reproducibility packaging gap:
default discovery omitted test reference modules and research/validation documents.
Added MANIFEST.in includes all tests/references, scripts, reports/benchmarks,
requirements, engineering documents and third-party notices. This changes source
archive contents only, not production code. No project license was selected.

Passed clean wheel installation and dependency consistency in **six environments**:
Python 3.11.18/3.12.16/3.13.18, each in core-only and optional-evaluation mode.
All runs used isolated interpreters from /tmp and verified installed package paths,
0.2.0 metadata, Requires-Python, py.typed, empty mandatory dependencies and no
License-Expression. Optional mode verified real PokerKit 0.7.8 equity -> EV;
core-only mode verified missing PokerKit plus injected-evaluator equity -> EV.

Wheel members match every production .py file; source archive includes all test
references, source validation reports, benchmark evidence, requirements and notices.
A wheel rebuilt from the source archive passed an additional clean Python 3.12
core-only smoke and dependency check. Nothing was uploaded to PyPI or GitHub Releases.
Build artifacts stay in /tmp/pp-v020-final-dist; they are local validation products,
not published release assets. CI repeats core-only wheel smoke on every interpreter.

Reproducible local build (after development requirements):

```sh
python -m pip wheel --no-build-isolation --no-deps --no-index --wheel-dir /tmp/pp-dist .
python -c "import setuptools.build_meta as b; b.build_sdist('/tmp/pp-dist')"
# Install the built wheel into a clean venv, then run with that interpreter:
/tmp/clean-venv/bin/python -I scripts/smoke_distribution.py --expected-version 0.2.0
# With the evaluation extra installed:
/tmp/evaluation-venv/bin/python -I scripts/smoke_distribution.py --expected-version 0.2.0 --evaluation
```

Smoke checks use installed files under the environment prefix, not repository
sys.path injection or editable imports. Core-only mode proves PokerKit absent and
its adapter fails specifically for the missing optional dependency while the core
executes injected-evaluator equity and EV. Optional mode uses real PokerKit 0.7.8
through the port. This is installation/contract smoke validation, not a security
sandbox, complete artifact reproducibility or cross-version bit-identical RNG claim.
Archive bytes are timestamp/build dependent; no deterministic-wheel claim is made.

## Benchmark and evidence audit

No benchmarks were rerun or replaced. All existing reports, ADRs and raw artifacts
are unchanged. Each historical aggregate hash is checked using the source manifest
at its measurement-era release, with every corresponding file unchanged today:

- V0.2A aggregate: 10 .py files from alpha.1, matches stored SHA-256
  `1fb51229e2f7b04ad504dd4f24ca966a51f683f19fbe1c8d3197b2853098f36b`.
- V0.2B aggregate: 13 .py files from alpha.2, matches both benchmark/calibration
  SHA-256 `b99778fe7ffa141f6a08d39949f37101fe7d723f6d8bc45acc4444ec52e481d9`;
  both script digests match. V0.2C per-file source/script hashes all match.

The current full source tree contains later additions, so its aggregate digest is
not expected to equal an earlier smaller manifest's digest. This is a manifest
scope difference, not evidence that historical measured algorithms changed.
Recorded methodology, environment, counts, derivations and report summaries agree.

| Historical workload | Measurement | Boundary |
| --- | --- | --- |
| V0.2A five/seven-card adapter | 6.37 / 96.27 µs per hand | Median of five 2,000-hand batch means; preconstructed inputs |
| V0.2B exact unknown river, 990 outcomes | 0.210411 s | Single warmed full request |
| V0.2B 100k MC samples, heads-up / multiway | 20.973482 / 31.519730 s | Single warmed batches including equity computation |
| V0.2C call / hypothetical bet | 2.479638 / 7.179917 µs | Five-batch median means including stated model construction |
| V0.2C 101-point sensitivity grid | 183.104160 µs per grid | Five batches of 100 grids |
| V0.2C precomputed exact / MC result integration | 8.918529 / 13.613104 µs | **Excludes equity computation**, five batches of 10k |

Historical hardware/software: V0.2B/C explicitly record Apple M4 Max / Mac16,6 /
36 GiB, macOS 15.7.3 arm64, CPython 3.12.16, PokerKit 0.7.8; V0.2A records macOS
arm64/interpreter and input hashes without claiming that its raw file measured a
hardware model. Detailed cold/profile/memory boundaries remain in original reports.
These are batch means/workloads, not per-request percentiles or strategic benchmarks.
Retain **~95% historical hand-evaluator profiling bottleneck**; no optimization is
introduced. **Full decision latency remains unestablished**.

## Remaining limitations and approval gates

No complete betting simulator, side-pot/unequal-contribution payout model, learned
behavior, trained strategy, strategic action selector, CFR, neural network, API or
website. Terminal assumptions and declared consistent units are caller obligations;
behavioral uncertainty is unmeasured; float uncertainty reports are approximate;
seven-card validation is sampled. Exact joint support grows combinatorially,
count budgets do not bound bytes/time, rejection can exhaust attempts and large
rational denominators/distributions can be expensive. Standard-library RNG replay
is not promised across versions. Project license remains undecided. Existing
checkout/setup-python Node.js 20 warnings are nonblocking (runner forces Node.js 24).

Final owner approval, merge/main CI, annotated tag/tag CI and publication remain
pending and unauthorized. All old prereleases, tags, commits, PRs, references,
derivations and raw evidence remain preserved. No force-push, squash or history
rewrite. **Total paid-service expenditure: $0.** No V0.3 work.

## Change inventory

New: MANIFEST.in, tests/test_mathematical_pipeline.py,
scripts/smoke_distribution.py, this report and proposed consolidated release notes.
Updated: pyproject.toml, tests/test_architecture.py, CI, AGENTS.md, README.md,
CHANGELOG.md, docs/roadmap.md, docs/architecture.md, docs/github-workflow.md and
consolidation checklist. No files under src/ or historical evidence changed.

## Consolidation review and remote evidence

Candidate [PR #7](https://github.com/MichelHabre/Poker-Pro-AI/pull/7) retains the
[final-head checks](https://github.com/MichelHabre/Poker-Pro-AI/pull/7/checks), exact
run IDs and validation follow-up after completion. The candidate must pass every
applicable job before final owner review. This immutable report records local
measurements and audit results; live final-head CI is not inferred from alpha.3.

## Final publication approval — 2026-12-07

Final technical approval superseded the candidate's stop-before-merge gate.
Approved head 46fb87878642c98ba2c6ec942a3c2df24f58ea80 passed all six checks:
[PR CI](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/47948131282) and
[branch CI](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/47948126852).
[PR #7](https://github.com/MichelHabre/Poker-Pro-AI/pull/7) merged as
`d51f4d29818dd17fe998e964d15bcfb6d473d71d`, preserving all four commits.
Its [merged-main CI](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/47948977751)
passed Python 3.11–3.13, including exhaustive validation on 3.12.

A separate documentation-only PR finalizes publication status. Production code,
public contracts, independent references, original reports/ADRs, benchmark scripts
and raw artifacts remain unchanged. The original consolidation snapshot above is
preserved, not reclassified as new measurements. Package version remains 0.2.0.
The [official regular-release record](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.2.0)
records the final documentation PR, validated release commit and main/tag CI results
completed after this documentation revision. GitHub prerelease=false; no PyPI upload.
No trained strategy, professional-level strategic performance or GTO convergence is
established. V0.3 is not authorized. Total paid-service expenditure: **$0**.

Publication-docs local recheck: CPython 3.12.16/macOS arm64, **305 normal tests
passed in 9.90 s**; **one exhaustive test passed in 23.88 s**, covering every
five-card hand, exact counts and all 7,462 ordered values. Strict typing passed
16 production modules and five scripts; dependency consistency, relative links
and whitespace passed. All 43 production/script/test/raw-artifact files are
byte-identical to approved head 46fb878. No benchmark was rerun or replaced.
