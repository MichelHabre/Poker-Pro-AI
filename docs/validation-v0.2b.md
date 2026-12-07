# V0.2B — Probability and Equity Intelligence

Historical pre-approval status (superseded by the release follow-up below):
implementation/validation on `feature/v0.2b-probability-equity`, not merged
or released. Intended version after final approval: v0.2.0-alpha.2 / 0.2.0a2.
The latest release remains v0.2.0-alpha.1; its tag and main are preserved. The owner
authorized local implementation through benchmarks, review, push, PR and remote CI.
Stop before merging, tagging, release publication or V0.2C work.

## Functionality and assumptions

[ADR 0002](decisions/0002-showdown-equity.md) records formulas and algorithms.
The standard-library-only core adds exact combinatorics, hypergeometric and physical
outs probabilities; budgeted runout enumeration; normalized static weighted ranges;
exact showdown equity; and explicitly requested Monte Carlo. The existing evaluator
is injected through HandEvaluator; no concrete PokerKit import enters the core.
The calculation assumes one common pot, independent static range priors conditioned
jointly on legal holdings, and uniform board completion given all holdings.
No betting, side pots, rake, action EV, learned opponent model or strategic advice.

```python
from poker_pro_ai.core.cards import parse_cards as cards
from poker_pro_ai.core.ranges import WeightedRange
from poker_pro_ai.core.equity import EquityEngine, EquityScenario
from poker_pro_ai.adapters.pokerkit_evaluator import PokerKitEvaluator

opponent = WeightedRange([(cards('KhKd'), 1), (cards('7c7d'), 2), (cards('AcAh'), 3)])
scenario = EquityScenario(cards('AsAd'), (opponent,), cards('2c3d7h9sTc'))
engine = EquityEngine(PokerKitEvaluator())
exact = engine.exact(scenario)  # win=1/6, tie=1/2, loss=1/3, equity=5/12
estimate = engine.monte_carlo(scenario, samples=1000, seed=20261207)
# estimate.uncertainty distinguishes empirical sampling error from range-model error.
```

The public result reports outright win, hero-tie and loss mass; expected fractional
share; all players' shares; evaluated outcomes/accepted samples; method and assumptions;
completion status; and, for MC, uncertainty and acceptance statistics. Fractions
preserve exact/rational weighted results and exact empirical sample proportions.
Only the normal and Hoeffding interval calculations use floating-point reporting.

Default exact planning caps: 100,000 outcomes and 100,000 candidate joint nodes,
checked before hand evaluation. Caps are configurable and failure is explicit.
Default MC attempt cap: 100*n. On exhaustion, the exception includes requested,
accepted and attempted counts, plus an incomplete partial estimate when available.
There is no silent exact-to-MC fallback or sequential conditional-prior shortcut.

## Mathematical and reference checks

- C(52,2)=1,326; C(50,3)=19,600; C(47,2)=1,081; C(50,5)=2,118,760.
- Nine outs: 9/47 for the next card; 1-C(38,2)/C(47,2) for at least one by the river.
- Hypergeometric distributions for every small population 1–8 were checked against
  independent subset enumeration, including exact probability conservation.
- Hero AsAd versus KhKd on 2c3d7h9s: 42 wins and 2 losses over 44 rivers, equity 21/22.
- River AsAd on 2c3d7h9sTc against weights (KhKd:1,7c7d:2,AcAh:3): win=1/6,
  tie=1/2, loss=1/3, equity=5/12. Fractional share population variance is 17/144.
- A conflicting two-range fixture has legal product masses 3/8,1/8,1/8; hero
  equity is 3/5. Naive sequential conditioning would incorrectly produce 3/4.
  Both production samplers are tested against the intended 3/5 model.
- Three-player AA/KK/QQ turn fixture yields equities (19/21,1/21,1/21). All player
  permutations preserve the corresponding shares. Suit relabeling preserves results.
- Board-only ties for 2/3/4/6 players return shares 1/2,1/3,1/4,1/6 respectively.
  A three-player case where only two players tie correctly shares by 2, not by 3.
- `tests/reference/showdown.py` independently takes Cartesian holding products,
  rejects illegal cards, enumerates small runout spaces and uses the earlier test-only
  rank-frequency classifier. It does not call production equity planning, sampling,
  probabilities, accumulation, or PokerKit. It shares PP Card and the mathematical
  best-of-21 hand-selection definition; it is not external certification.
- Preflop exact with a dead-card-constrained board universe, small flop/unknown
  spaces, full unknown-opponent river support, turn fixtures, blockers, impossible
  joint supports, bounded attempt exhaustion, no duplicate cards across players or
  board, global RNG isolation and private seeded/injected RNG replay are covered.
- Pointwise win+tie+loss=1 and all-player common-pot shares sum exactly to 1.
- CI uses predetermined seeds and sample sizes with a conservative union-Hoeffding
  tolerance (failure bound at most 1e-9 for 16 comparisons), not an assertion that
  a nominal normal CI must cover exactly 95% of a handful of random runs.

## Validation evidence

Initial local run on macOS arm64 / CPython 3.12.16, pytest 8.4.2, mypy 1.18.2:
**167 normal tests passed** in 9.58 s; strict mypy passed on 13 production modules.
The retained V0.2A slow test passed all **2,598,960** five-card hands with exact full
reference keys, category counts and all **7,462** values' ordering in **23.94 s**.
Normal and exhaustive tests are separate commands:

```sh
python -m pytest
python -m pytest -m slow -s
python -m mypy
python -m pip check
python scripts/benchmark_equity.py --counts 1000,10000,100000
python scripts/calibrate_equity.py
```

Final local counts, calibration observations and benchmark artifacts are recorded
below. Remote CI is linked from the feature PR after publication. Earlier V0.2A release results remain
historical evidence in their own reports; no published tag is modified.

## Performance measurements

Environment: macOS 15.7.3 arm64, CPython 3.12.16, PokerKit 0.7.8, Apple M4 Max,
Mac16,6, 36 GiB physical memory (sysctl). Seed 20261207. Raw reproducible data:
[benchmark JSON](benchmarks/v0.2b-macos-python312.json). Script/source fingerprints
identify the measured files; the base revision is 312b859, with uncommitted benchmark
scripts at measurement time. Existing evaluator implementation was not optimized.

Each row below is one warmed measurement, not a latency percentile or a repeated
batch median. Scenarios/ranges were preconstructed; timing includes engine planning,
range conditioning, evaluation and accumulation, but not client-side range parsing.
Warmup was 100 MC samples (or a full exact request). Exact references for MC are
reported by the exact engine; separate independent fixtures validate that engine.
No other CPU-heavy validation was run concurrently with these measurements.

| Workload | Outcomes/samples | Seconds | Outcomes/accepted samples per second | Absolute error vs exact |
| --- | ---: | ---: | ---: | ---: |
| exact_river_unknown | 990 | 0.210411 | 4705.1 | 0.00000000 |
| exact_turn_known | 44 | 0.009026 | 4874.9 | 0.00000000 |
| exact_flop_known | 990 | 0.201691 | 4908.5 | 0.00000000 |
| heads_up_unknown_river | 100,000 | 20.973482 | 4767.9 | 0.00058889 |
| multiway_known_turn | 100,000 | 31.519730 | 3172.6 | 0.00016810 |
| weighted_river | 100,000 | 21.296187 | 4695.7 | 0.00027667 |
| narrow_overlap | 100,000 | 31.796916 | 3145.0 | 0.00069000 |
| conflicting_rejection (incomplete) | 196 | 0.266850 | 734.5 | 0.00000000 |
| conflicting_joint | 100,000 | 30.356048 | 3294.2 | 0.00000000 |

All MC workloads also have 1,000- and 10,000-sample measurements in the raw artifact.
A zero error for the deliberately degenerate conflicting case is not evidence that
a tiny partial sample is generally accurate. Rejection capped at 2*n proposals in
that stress test accepted only **1/1,000**, **17/10,000**, and **196/100,000** requested
samples, with 99.95%, 99.915% and 99.902% rejection. Every such result is explicitly
incomplete. Bounded enumerated_joint sampling of the same model completed all three
sample counts with zero rejection; this support happens to contain one legal joint.
The ordinary narrow-overlap case rejected about 37.4% of proposals at 100,000 samples.

Fresh-process first requests (imports plus 1,000 samples, or complete exact request)
took about **0.140–0.456 s** across cases; each cold case was separately launched.
The JSON's requested field in cold exact rows is an ignored MC count argument;
exact outcomes are the actual complete runout count. Warm and cold have different
measurement boundaries and are not direct latency-ratio estimates.
Separate tracemalloc runs at 1,000 MC samples (or full exact) measured about
**7–551 kB** peak traced Python allocation, depending on workload. This is neither
RSS nor a peak-memory claim for 100,000 samples or unrestricted exact enumeration.

A separate 1,000-sample heads-up cProfile run spent about **95%** of cumulative engine
time in hand evaluation, especially PokerKit's generic best-of-21 lookup path.
Profiling instrumentation changes absolute timing; use the unprofiled rows for
throughput. No caching/native backend/early winner shortcut was introduced. Exact
joint Cartesian planning and low rejection acceptance remain additional bottlenecks.
These workloads do not establish professional-play, large-scale-training or a
long-term inference latency target.

## Monte Carlo accuracy and calibration

[Raw calibration observations](benchmarks/v0.2b-calibration-python312.json) retain
all trials for seeds 0–19, selected before execution, at n=100/1,000/10,000. The
three-point fractional-share fixture has independent mean 5/12 and population
variance 17/144. Theoretical RMSE is sqrt((17/144)/n); actual error is measured
against that analytic value, not another application's estimate.

| Samples per seed | Observed RMSE | Theoretical RMSE | Normal 95% CI coverage | Hoeffding coverage |
| --- | ---: | ---: | ---: | ---: |
| 100 | 0.03516430 | 0.03435921 | 18/20 | 20/20 |
| 1,000 | 0.00916348 | 0.01086534 | 20/20 | 20/20 |
| 10,000 | 0.00313254 | 0.00343592 | 20/20 | 20/20 |

Twenty seeds are a descriptive experiment, not proof of nominal interval calibration.
At n=100 the normal interval missed twice; asymptotic coverage can be imperfect,
particularly with small/discrete samples. No CI assertion demands a particular
empirical coverage fraction. All 60 Hoeffding intervals covered in this experiment,
which also is not a claim that every future interval must cover. Range-model error
is separate and unmeasured. Reported estimator variance is for fractional pot shares,
not win indicators; observed zero variance never proves population certainty.

The 100,000-sample benchmarks had absolute equity errors 0.000589 heads-up unknown,
0.000168 multiway turn, 0.000277 weighted river and 0.000690 narrow overlapping
ranges. Errors need not decrease monotonically for every fixed-seed single run.
Rejection-cap stress results are explicitly incomplete and are not counted as
completed 100,000-sample estimates. No large-scale training was performed.

## Final local validation and critical review

| Interpreter (macOS arm64) | Final normal suite | Strict production typing |
| --- | --- | --- |
| CPython 3.11.18 | 168 passed, 1 slow deselected; 9.98 s | Passed, 13 modules |
| CPython 3.12.16 | 168 passed, 1 slow deselected; 9.73 s | Passed, 13 modules |
| CPython 3.13.18 | 168 passed, 1 slow deselected; 10.25 s | Passed, 13 modules |

The retained slow test passed separately in 23.94 s, as recorded above. The later
added normal fixture independently checks all 990 known-opponent flop runouts,
with equity 907/990. The earlier 167-test rows are historical intermediate counts.
Both new research scripts also passed strict mypy. `pip check`, documentation link
checks and `git diff --check` passed. Core-only isolation now imports all three new
core modules and executes exact equity through an injected test evaluator without
site-packages/PokerKit. It compares values despite different physical representatives.

This was a separate critical engineering review pass, not an external human audit.
Review checked rational normalization and zero-weight/blocker semantics; constant
runout count in exact weighting; global versus sequential range conditioning;
unbiased integer ticket sampling; disjointness across all players/board; winner-set
fractions; bounded planning before evaluation; incomplete-attempt handling; RNG
ownership; variance/CI formulas; and independence of test references. No remaining
confirmed production correctness defect was found.

During implementation, a valid confidence very close to 1 exposed potential
floating-point rounding in the upper normal quantile (1-alpha/2 rounding to 1).
The implementation uses the symmetric lower quantile instead, and an extreme-
confidence regression test protects it. The bound remains approximate normal
inference, not a finite-sample calibration claim. Small-sample and observed-zero-
variance cases explicitly omit that interval; Hoeffding remains available.
Review strengthened coverage with cross-player/dead-card/runout collision checks,
core-only injection, bounded joint sampling and the independent full-flop fixture.
These improvements are normal tests; no production evaluator, caching strategy,
network API, game simulator or speculative optimization was added.

Known computational limits: exact plans materialize bounded legal joint lists;
broad multiway support is exponential and can exceed either budget. Independent
rejection may waste most attempts. Integer ticket arithmetic is exact for the
represented rational masses but very large weight denominators can be costly.
No wall-clock or byte-memory bound is promised by a count budget. Cold-start/memory
measurements are for the specified small workloads, not arbitrary requests. Standard
library RNG replay is only validated for the local cases/interpreters used, not
promised across versions. The range model is assumed, not learned or validated as
an accurate model of a real opponent. The core is not advertised as thread-safe.

The feature branch must pass remote Python 3.11/3.12/3.13 CI at the final PR head,
including the retained exhaustive test on 3.12. Final PR/run links are the current
remote evidence; earlier milestone CI is not a substitute. No paid services were
introduced: **total paid-service expenditure $0**. Stop before merge or release.

## File inventory

- `.github/workflows/ci.yml`
- `AGENTS.md`
- `CHANGELOG.md`
- `README.md`
- `docs/architecture.md`
- `docs/benchmarks/v0.2b-calibration-python312.json`
- `docs/benchmarks/v0.2b-macos-python312.json`
- `docs/decisions/0002-showdown-equity.md`
- `docs/github-workflow.md`
- `docs/roadmap.md`
- `docs/validation-v0.2b.md`
- `scripts/benchmark_equity.py`
- `scripts/calibrate_equity.py`
- `src/poker_pro_ai/core/equity.py`
- `src/poker_pro_ai/core/probability.py`
- `src/poker_pro_ai/core/ranges.py`
- `tests/reference/showdown.py`
- `tests/test_architecture.py`
- `tests/test_equity.py`
- `tests/test_probability.py`
- `tests/test_ranges.py`

## Release approval follow-up — 2026-12-07

The preceding implementation/review record is retained as historical evidence; its
stop-before-merge gate was superseded by explicit final owner approval. Approved
head `ff3e671fd8b52c3181f5bb148a046648d746012a` passed remote Python 3.11/3.12/3.13
[PR CI](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/47935547845).
[PR #3](https://github.com/MichelHabre/Poker-Pro-AI/pull/3) merged as
`2ff8a64ffe873bdbdbb799b2d1859dd6010b1d55`, retaining all four incremental commits.
[Implementation merged-main CI](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/47937283347)
validates that revision separately. Release preparation changes metadata/docs and
the installed-version assertion only; production, reference and measurement code,
and both raw JSON artifacts, remain byte-for-byte unchanged.

The approved version is v0.2.0-alpha.2 / 0.2.0a2. The
[official prerelease record](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.2.0-alpha.2)
contains the final release-preparation PR, validated release commit, merged-main
and tag CI links and final test count. **Full decision latency has not been
established.** [Future optimization candidates](future-optimizations.md) are
recorded only; no optimization or V0.2C work is included. Earlier tags/reports
remain unchanged. Total paid-service expenditure: **$0**.

Release-preparation local recheck (macOS arm64, CPython 3.12.16): **168 normal
tests passed in 9.79 s**; **one exhaustive slow test passed in 24.50 s**, matching
all category counts and 7,462 ordered values. Strict mypy passed for 13 production
modules and both scripts; dependency consistency, relative documentation links and
`git diff --check` passed. A byte comparison against approved head ff3e671 verified
all 23 production/reference/script/raw-artifact files unchanged. Performance tables
remain the original historical measurements; no benchmark was rerun or invented.
