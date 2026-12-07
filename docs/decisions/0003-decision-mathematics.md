# ADR 0003 — Decision-point expected values, not a poker policy

Historical pre-approval snapshot (superseded by the release follow-up below).
Date: 2026-12-07. Status: V0.2C authorized implementation, pending final review.
Intended prerelease after approval: v0.2.0-alpha.3 / Python 0.2.0a3. Current package
metadata stays 0.2.0a2. No merge, tag, release or V0.3 is authorized.

## Boundaries and units

`core.expected_value` provides immutable discrete net-chip distributions and affine
probability models. `core.decision_math` provides explicit terminal pot models and
pairwise stack metrics. `core.equity_value` consumes the existing EquityResult;
it does not call an evaluator or compute equity. All use the standard library and
existing contracts; no dependency, strategy engine, action selector or API is added.
Existing probability/range/equity/evaluator implementations remain unchanged.

All amounts share one caller-declared integer chip unit. Remaining stacks, costs,
pots, bets and blinds are integers (booleans/floats/Fractions are rejected), stocks
are nonnegative, and blinds are positive. Discrete *net* outcomes and net blind
conversions may be signed integers. Expectations and coefficients are rational,
including fractional pot-share expectations; no fractional chip payout/rounding
policy is simulated. The library cannot detect mixed caller units.

The reference is the current decision: previously committed chips belong to the
existing pot and are sunk, never subtracted again. Folding has incremental EV zero.
An EV may include recovering previously contributed chips from the pot, since it
measures future receipts minus *new* spending. This is not whole-hand profit.

## Discrete mathematics and equality boundaries

ChipDistribution accepts (integer net outcome x_i, probability p_i) events and
requires sum p_i = 1 exactly, with p_i in [0,1]. It never normalizes invalid mass.
Repeated chip outcomes and zero-probability events are valid. An empty or all-zero
mass distribution is invalid. Mean mu = sum p_i*x_i; population outcome variance
= sum p_i*(x_i-mu)^2. This variance is not the uncertainty of a sampled mean.
Standard deviation is an approximate float square root; oversized float reports
fail explicitly while exact mean/variance remain available.

Reuse existing `ranges.rational_weight` for probability conversion: integers and
Fractions remain exact; finite float probabilities denote Fraction(str(value)).
Thus 0.1/0.2/0.7 sum exactly to one but (0.1+0.2)/0.7 do not. No epsilon repair.
Exact signed coefficients/reference values accept only integers or Fractions.

AffineValue is a*p+b on p in [0,1]. Equality to explicit reference r has root
(r-b)/a if a != 0, even when outside [0,1]. A zero slope has equality everywhere
or nowhere. Roots are never clamped; the slope determines inequality direction.
For two outcomes +gain and -loss, zero EV requires p=loss/(gain+loss), with the
all-zero case rejected as nonunique. Comparison returns a numeric difference and
relation, never an action. Model differences require an explicitly shared parameter;
this does not assert that conditional and unconditional equities are interchangeable.

Sensitivity evaluates only caller-supplied probabilities. Exact interval images
reorder endpoints for negative slopes; they have no automatic statistical meaning.
A new bet size is a separate model requiring separately supplied response/equity
assumptions. No optimizer assumes response invariance across bet sizes.

## Terminal call and check

Let Q be pot before the opponent's new bet O; P=Q+O is the current pot including
that addition; C is the additional cost to hero. from_opponent_bet(Q,O,C) keeps all
three explicit: C is not inferred to equal O. Final common pot T=P+C.

With fractional expected share e, EV(call)=e*T-C. Winning outright receipts T less
new cost C give P; losing gives -C; a k-way hero tie gives T/k-C. Break-even equity
is C/T and equity difference is e-C/T. Reward-to-cost pot odds are P/C, distinct
from cost-as-fraction-of-resulting-pot C/T. At C=0 the ratio P/C is undefined; at
P=C=0 the threshold is undefined although EV=0 for all equities. No infinities or
arbitrary thresholds are returned. Fold EV=0. Terminal check-to-showdown EV=e*P,
not zero. Its e is separately supplied, not inferred from a bet's called range.

These formulas require no future spending and full eligibility for the declared
common pot. They do not validate legal calls or unequal contribution reconciliation.
For multiway EquityResult, only the explicitly assumed common-pot share is valued;
there is no side-pot/payout model. Nonterminal use requires a separate future-action
model; this milestone does not provide one.

## Hypothetical heads-up bet model

P is existing pot, B the new exactly matched bet. Only two opponent responses exist:
fold with supplied f or call with supplied c=1-f; value() requires both masses and
checks conservation. Conditional showdown equity on a *call* is supplied separately.
No raises, future betting, rake, side pots or behavior prediction.

EV(bet)=f*P+(1-f)*[e_called*(P+2B)-B]. If the opponent folds, the new bet is refunded,
so incremental net receipts are P. If called, hero spends B and receives a share
of P+2B. Holding f fixed yields affine slope (1-f)*(P+2B) in called equity; holding
e_called fixed yields slope P-EV_called in f and intercept EV_called.

Pure bluff e_called=0, reference zero: f=B/(P+B), unless P=B=0 (every f indifferent).
A separately specified reference, such as terminal checking, changes that boundary.
If called EV exceeds P, the fold-sensitivity slope is negative: more folds can
*lower* this model's EV. A root can be outside [0,1], or equality all/nowhere.
B=0 is a permitted degenerate mathematical input, not evidence of a legal bet.

## Equity integration and uncertainty

value_equity uses result.equity (expected fractional share), not outright win or
win+tie/2. It retains source object identity: method, assumptions, counts, sampling
metadata and completion remain accessible. Boundary checks enforce conservation,
nonempty counts, known exact/MC methods and metadata consistency. They do not audit
how a caller obtained a result or authenticate an experiment. Exact results have no
sampling interval; an exact result does not imply the opponent model is correct.

Incomplete samples are rejected by default. Explicit allow_incomplete=True keeps
the source visibly incomplete; no result is relabelled complete/exact. Optional
sampling intervals are inherited conditional on the source iid sampling assumptions;
an incomplete estimate is not represented as fulfillment of a requested precision.

For Y=a*X+b with fixed supplied a,b, E[Y]=a*E[X]+b, empirical outcome sample variance
scales by a^2 and the standard error of the estimated mean scales by |a|. Normal and
Hoeffding interval endpoints are transformed and reordered when a<0. n=1 variance
and SE remain None; unavailable normal intervals remain None even when a=0. Known
constant transforms still have point interval images. Zero observed variance never
creates a new claim of population certainty. Float reports fail explicitly when
coefficients/derived uncertainty overflow; rational point EVs remain available.

Sampling uncertainty is distinct from range/behavior/model uncertainty. There is
no estimate of folding-frequency error, covariance across models, or uncertainty
in bets/pots. Difference of two affine models with an explicitly shared equity
source can be transformed once; separately valued estimates cannot be treated as
independent errors without an externally justified covariance model.

## Metrics and performance scope

Pairwise effective stack=min(two specified remaining stacks); there is no global
multiway effective-stack inference. SPR=specified stack/current pot, bet proportion
=new bet/pre-bet pot, and signed chip-to-BB=amount/positive blind. Zero ratio
denominators fail explicitly. Betting legality and stack commitment are V0.3 work.

Benchmarks isolate mathematics and integration over precomputed exact/MC results
from the cost of obtaining equity. Retain the historical approximately 95% evaluator
profiling bottleneck; no evaluator/equity optimization is implemented. Full decision
latency, professional strategic strength, GTO convergence and trained AI capabilities
remain unestablished. See the V0.2C validation report for measurements and review.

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
