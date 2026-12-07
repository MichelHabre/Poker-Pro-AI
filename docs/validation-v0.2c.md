# V0.2C — Expected Value and Decision Mathematics

Historical pre-approval snapshot (superseded by the release follow-up below).
Date: 2026-12-07. Status: implemented on `feature/v0.2c-expected-value`, pending
final owner review. Authorized through validation, benchmarks, critical review,
push, PR and remote CI only. Stop before merge/tag/release or V0.3. Intended
prerelease after approval: **v0.2.0-alpha.3**, Python **0.2.0a3**. Package metadata
remains **0.2.0a2** until release preparation is separately approved. V0.2B release
`e24894f51f0496be85981f1c9483dd5c38ea125f` and all published tags remain unchanged.

## Functionality, formulas and assumptions

[ADR 0003](decisions/0003-decision-mathematics.md) specifies units, formulas,
reference points, undefined cases and architecture. All chip stocks/costs are
nonnegative integers in one declared unit; discrete net outcomes are signed
integers. Expectations, variance, thresholds and equality roots use Fraction.
Previously committed chips are sunk at the current decision; fold EV is zero,
not the negative of a previous contribution. No whole-hand-profit claim is made.

- Discrete events require probability mass exactly one, without normalization.
  Mean=sum p*x; population outcome variance=sum p*(x-mean)^2; standard deviation
  is an approximate float square root. Zero-probability/degenerate outcomes work.
- For pre-bet pot Q and opponent's new bet O, current pot P=Q+O. Additional call
  cost C is explicit, not inferred from O. Final common pot T=P+C, pot odds=P/C,
  threshold=C/T, call EV=e*T-C, equity gap=e-C/T. A free call has undefined P/C;
  an empty free pot has no unique break-even threshold but EV is identically zero.
- Terminal check-to-showdown EV=e_check*P. It is not assumed zero or assigned the
  equity of a different conditional called range.
- Heads-up bet-or-fold/call EV=f*P+(1-f)*[e_called*(P+2B)-B]. B is the exactly
  matched new bet; no raises, later betting, rake or side pots. Both response
  masses must sum to one, and called equity is supplied separately. Pure bluff
  zero-EV root=B/(P+B), with the all-zero model explicitly nonunique.
- Generic affine a*p+b equality to reference r has root (r-b)/a. Constant models
  distinguish everywhere/nowhere equality; roots outside [0,1] are not clamped.
  A negative slope reverses the direction of a profitability inequality.
- Exact interval images and supplied probability grids provide sensitivity only.
  Two model differences require an explicitly shared parameter. No action choice,
  bet-size optimization or invariance of response assumptions is inferred.
- Pairwise effective stack=min(two specified stacks), SPR=specified stack/pot,
  bet proportion=bet/pre-bet pot, signed BB conversion=amount/positive blind.
  Zero denominators, invalid units and ambiguous global multiway stack inference
  are rejected or excluded by the two-player signature.

## Equity integration and uncertainty

`value_equity` consumes the existing EquityResult without computing equity or
importing PokerKit. It uses expected fractional pot share, not outright win or
win+tie/2; exact source identity preserves method, assumptions, counts, sampling
metadata and completion. One declared common pot/full eligibility is required;
this does not implement payouts with unequal contributions or side pots.

Incomplete results are rejected by default. Explicit partial-result opt-in retains
the incomplete flag/counts; it never fulfils a requested precision silently.
Boundary checks cover conservation, fractional tie bounds, method/completion,
sample counts, rejection rates, confidence/interval bounds and moment consistency.
This is not authentication or independent revalidation of an arbitrary experiment.

For Y=a*X+b with fixed coefficients, empirical sample variance in chip² is a²*s²,
SE of mean EV is |a|*SE_X, and normal/Hoeffding interval endpoints are affine
transforms, reordered for a<0. Point EV is rational. Undefined n=1 variance/SE
and unavailable normal intervals remain explicit; zero observed variance does not
prove population certainty. Floating reports fail on overflow instead of producing
nonfinite values. Approximate float reporting can still round/underflow at extremes.

These intervals concern sampling error conditional on the supplied model. They do
not quantify range/behavior errors, covariance across separate estimates, future
actions or uncertainty in pots/bets. For a shared source one may transform the
explicit affine *difference* once; no independence assumption is automatically made.

## Independent mathematical validation

The new reference [decision_payoffs.py](../tests/reference/decision_payoffs.py)
imports no production code. It settles individual terminal cashflow tickets by
subtracting new spending and receiving the winning fractional pot, and uses
standard-library statistics over explicit equally likely outcomes. It shares the
specified terminal payoff definition, not production EV/threshold/model helpers;
this is algorithmic/reference evidence, not third-party certification.

- Required example: pre-bet pot 100, new opponent bet 50, current pot 150, call
  cost 50, resulting pot 200. Threshold=1/4; call EV at 2/5 is +30, at 1/4 is 0,
  at 0 is -50, at 1 is +150. Fold=0 at this decision point.
- Existing pot 100, pure bluff bet 50: zero-EV fold threshold 1/3. Check directly
  to showdown at equity 2/5 is +40; comparing that reference to the bluff model
  gives a different indifference boundary, 3/5.
- Net distribution (-50 with mass 1/2, 0 with 1/4, +150 with 1/4) has mean 25/2,
  variance 26875/4. All 256 four-ticket distributions over {-3,0,2,7} match
  independent standard-library mean and population variance exactly.
- A small grid checks 343 binary call settlements (7 pots × 7 costs × 7 win counts),
  196 k-way tie settlements and 256 fold/call bet settlements by event cashflows.
  Exact equality, conservation, monotonicity and chip scaling are checked.
- Precomputed real equity fixture: weighted river share 5/12, outright win 1/6.
  Terminal call valuation is 100/3, not the value obtained from win probability.
  Board-only ties with 2/3/4/6 players preserve the 1/k share and common-pot EV.
- Independent six-ticket fractional observations {1,0,0,1/2,1/2,1/2} validate EV
  sample variance and SE through explicit transformed cashflows, including
  positive, negative and zero slopes and interval endpoint ordering.
- Real seeded Monte Carlo integration, n=1, observed-zero-variance, incomplete
  sampling exceptions, explicit partial opt-in, malformed metadata and float
  reporting overflow are covered. Core-only isolated execution excludes PokerKit.

## Executed checks

Environment: macOS 15.7.3 arm64, pytest 8.4.2, mypy 1.18.2, PokerKit 0.7.8.
Normal and slow tests are separate; no previously validated test was removed.

| Interpreter | Normal tests | Strict production typing |
| --- | --- | --- |
| CPython 3.11.18 | 297 passed, 1 slow deselected; 10.34 s | 16 modules passed |
| CPython 3.12.16 | 297 passed, 1 slow deselected; 9.78 s | 16 modules passed |
| CPython 3.13.18 | 297 passed, 1 slow deselected; 10.27 s | 16 modules passed |

The retained exhaustive test: one passed, 297 normal tests deselected, 24.36 s. It checks all **2,598,960** five-card
hands against independent full keys, exact nine-category counts and complete
ordering of all **7,462** comparison values. Existing sampled seven-card and
independent equity/calibration checks remain in the suite; no complete seven-card
exhaustion or external strategic validation is claimed.

Strict mypy also passed all three measurement scripts. Dependency consistency,
relative documentation links, source/artifact fingerprints and whitespace checks
are recorded at final publication. Remote CI must cover the final PR head on
Python 3.11/3.12/3.13, with exhaustive validation on 3.12; PR/run links are retained
in the PR record and completion report, not substituted by older release CI.

```sh
python -m pytest
python -m pytest -m slow -s
python -m mypy
python -m mypy scripts/benchmark_equity.py scripts/calibrate_equity.py scripts/benchmark_decision_math.py
python -m pip check
python scripts/benchmark_decision_math.py > benchmark.json
```

For local additional interpreters, existing free temporary environments were
reinstalled editable with uv --no-index --no-deps --no-build-isolation; uv is not
a project dependency. Each environment's dependency consistency was checked.

## Performance measurements

[Raw artifact](benchmarks/v0.2c-macos-python312.json) preserves all five raw batch
timings, interpreter/dependency versions, hardware, source/script SHA-256 hashes,
precomputation timings, separate allocation peaks and profile output. Source base
is 4a13199; the measurement script/workflow/artifact were uncommitted at that point.
An initial sandboxed measurement could not read hardware sysctl; the final recorded
measurement used authorized hardware-read access. Original prior-milestone raw
artifacts remain unchanged. No CPU-heavy validation ran during these measurements.

Hardware/software: **Apple M4 Max, Mac16,6, 36 GiB RAM (38,654,705,664 bytes),
macOS 15.7.3 arm64, CPython 3.12.16, PokerKit 0.7.8**. 100 warmup operations per
workload, then five batches. Default batch count=10,000 operations; sensitivity
uses 100 batches-of-grid operations per measured repetition, each with 101 points.
Values below are medians of batch means, **not request latency percentiles**.
Harness call/loop overhead is measured separately and is not subtracted.

| Workload | Ops/batch × repeats | Median batch mean (µs/op) | Ops/s | Separate traced peak bytes |
| --- | ---: | ---: | ---: | ---: |
| Empty harness | 10,000 × 5 | 0.015475 | 64,620,374 | 120 |
| Discrete mean, including distribution validation/construction | 10,000 × 5 | 3.783888 | 264,279 | 952 |
| Discrete variance, including distribution validation/construction | 10,000 × 5 | 6.259925 | 159,746 | 1,152 |
| Pot odds and threshold, including two call-context constructions | 10,000 × 5 | 0.846704 | 1,181,050 | 216 |
| Terminal call, including affine model construction | 10,000 × 5 | 2.479638 | 403,285 | 776 |
| Hypothetical bet, explicit responses and affine construction | 10,000 × 5 | 7.179917 | 139,277 | 968 |
| Sensitivity grid of 101 supplied probabilities | 100 × 5 | 183.104160 | 5,461 grids | 16,944 |
| Precomputed exact EquityResult integration | 10,000 × 5 | 8.918529 | 112,126 | 1,104 |
| Precomputed estimated EquityResult integration | 10,000 × 5 | 13.613104 | 73,459 | 1,128 |

Probabilities, scenario/ranges, integration model and sensitivity fractions were
preconstructed. Exact/MC integration includes boundary validation and output
allocation, **excluding equity computation**. The separate excluded 3-outcome exact
precomputation took 0.000728 s; 1,000 MC samples took 0.214072 s (seed 20261207).
These one-off equity setup timings are not evaluator performance estimates.

Tracemalloc is a separate instrumented pass over min(batch count,1000) discarded
results: 1,000 operations for ordinary rows, 100 grids for sensitivity. It is not
RSS, retained-results memory, equity-engine memory or a large-request bound.
The separately instrumented 1,000-operation estimated-integration profile attributes
about 0.046/0.059 cumulative seconds to source validation, with Fraction conversion,
comparison and record allocation prominent. Profiling changes timings; use unprofiled
batch data for throughput. No optimization was introduced.

The historical V0.2B approximately **95% hand-evaluator profiling bottleneck** remains
documented and unmodified. **Full decision latency has not been established**.
Mathematical microseconds exclude card evaluation, future game state, strategy,
networking and application overhead; no professional-strength or training-throughput
claim follows. Performance outside these fixed small workloads remains unmeasured.

## Critical review and corrections

A separate critical engineering review pass examined exact mass validation, sunk-
cost bookkeeping, integer units, tied shares, reference independence, root direction,
conditional called equity, explicit check reference, partial-result labeling and
uncertainty propagation. It is not an external human audit.

Confirmed validation gaps in the new integration boundary were corrected in
`4a13199`: caller-constructed results could supply inconsistent variance/SE/counts,
an n=1 sample variance/normal interval, or impossible fractional tie shares while
passing earlier conservation checks. The boundary now verifies SE=sqrt(s²/n),
required/undefined moments, missing normal CI for observed zero variance, and hero
share bounds win+tie/player_count <= equity <= win+tie/2. Six regression cases
protect these gaps; released V0.2B source/algorithms were not modified. Assumption
metadata also rejects a single string mistaken for a sequence of statements.

No remaining confirmed production correctness defect was found in the reviewed
scope. Strict typing and independent tests do not establish a complete poker policy.

## Limits and release gate

All models depend on caller-supplied terminal assumptions, declared consistent units,
common-pot eligibility and static response distributions. No inference of legal
bets, min-raises, future betting, side pots, payout rounding, range accuracy or
opponent folding frequency is provided. Exact rational arithmetic may be costly
for large denominators/distributions. Iterable input memory is not resource-bounded.
Standard deviation and uncertainty reports are approximate floats with explicit
overflow rejection; no arbitrary-precision square-root/interval guarantee is made.

No full simulator, automated strategy/action or bet-size optimizer, professional
strategic validation, GTO convergence, CFR, neural network, training, recognition,
website, external integration or API was added. No evaluator/equity optimization
was performed. Preserve all previous reports, commits and immutable published tags.
V0.3 is not started. **Total paid-service expenditure: $0**.

## Change inventory

New: three core modules (`expected_value`, `decision_math`, `equity_value`), three
normal test modules, independent test reference, measurement script and raw JSON,
ADR 0003 and this report. Updated: AGENTS.md, README.md, CHANGELOG.md,
docs/architecture.md, docs/roadmap.md, docs/github-workflow.md,
tests/test_architecture.py and CI script typing. No package/dependency version
change or prior report/artifact modification belongs to this implementation.

## Release approval follow-up — 2026-12-07

The earlier approval gates describe the preserved implementation/review snapshot.
Final technical approval authorized [PR #5](https://github.com/MichelHabre/Poker-Pro-AI/pull/5)
merge at d14975477847814d04dd7caf29b41149d22c665f, retaining all five commits.
Approved head 390f046ee94a0979aa665b9b0ad4dd0cf09729db passed all six branch/PR
checks. Release preparation changes metadata to 0.2.0a3, the installed-version
assertion and documentation only; mathematical production/reference/measurement
code and all raw benchmark artifacts remain unchanged.

The [official v0.2.0-alpha.3 prerelease](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.2.0-alpha.3)
retains release-preparation PR, final commit, merged-main/tag CI and validation
links. V0.2A/B/C complete the initial mathematical foundation in separate preserved
prereleases, without establishing strategic strength or full decision latency.
Integration benchmarks exclude equity computation. A consolidated v0.2.0 release
and V0.3 require separate approval; no optimization is included. Total paid-service
expenditure: **$0**.

Release-preparation recheck on macOS arm64 / CPython 3.12.16: **297 normal tests
passed in 9.82 s** and the retained **exhaustive test passed in 24.13 s**. Strict
mypy passed 16 production modules and three scripts; dependency consistency,
relative documentation links, whitespace and raw benchmark hashes passed. All
29 production/reference/script/raw-artifact files remain byte-identical to the
approved head; no measurements were rerun or replaced. The implementation merge
[main CI](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/47943787227)
passed Python 3.11–3.13. Final-main/tag evidence is in the official release record.
