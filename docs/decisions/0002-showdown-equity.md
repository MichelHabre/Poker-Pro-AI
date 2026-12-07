# ADR 0002 — Equity before a betting simulator

Date: 2026-12-07. Status: accepted for the approved V0.2B prerelease v0.2.0-alpha.2.

## Scope and dependency direction

A terminal showdown model only requires fixed hero cards, a partial board, dead
cards, static opponent holding distributions, a model of missing cards, and a
hand comparator. Betting state, actions and payout simulation are not prerequisites.
V0.2B therefore precedes V0.2C expected value/pot odds and V0.3 simulator/typed game
state contracts. None of those later milestones is implemented or authorized here.

`core.probability`, `core.ranges` and `core.equity` use only the standard library
and existing Card, Deck and HandEvaluator contracts. EquityEngine receives an
explicit evaluator instance; PokerKit is used only at composition sites in tests
and scripts through the existing adapter. Neither a default concrete evaluator nor
a new dependency is introduced. Existing five/seven-card contracts remain unchanged:
partial boards are completed before any evaluation, never sent as six-card hands.
Final approval authorizes release metadata 0.2.0a2; the mathematical implementation
and benchmark artifacts are preserved unchanged during release preparation.

## Probability and range semantics

Combinatorial probabilities use exact Fraction arithmetic. C(N,n)=0 for n>N;
negative/non-integer counts are invalid. Hypergeometric mass is
C(K,k) C(N-K,n-k) / C(N,n), with impossible hit events assigned zero. At least one
of K outs in n draws has probability 1-C(N-K,n)/C(N,n). A physical-outs helper
rejects known/duplicate outs and excludes all known cards. These are draw-completion
probabilities, not win probabilities: dirty outs and opponent strength are not
inferred. Runouts are unordered combinations, uniform for terminal showdown.

WeightedRange stores immutable normalized Fraction masses over canonical physical
holdings. Class constructors require explicit per_combination or per_class mode;
per_class mass is divided over the original 6/4/12 physical combinations. Blockers
remove physical mass and then renormalize; they do not restore each surviving
class's original mass. Duplicate physical entries (including reversed and zero
weight entries) are rejected. Zero weights are removed; negative/nonfinite or empty
ranges fail. Finite float inputs mean their decimal str(value), not an assertion
that arbitrary binary floating-point weights are exactly known in the real world.

## Joint model and exact equity

Opponents are labelled. For their holdings h=(h1,...,hm), let L be the support with
all holdings mutually disjoint and disjoint from K (hero, known board and dead
cards). Given normalized marginal priors wi, define:

- Z = sum over h in L of product_i wi(hi).
- P(h | legal) = product_i wi(hi) / Z.
- R = C(52-|K|-2m, 5-b), where b is the known board length (0,3,4,5).
- P(h,r | legal) = product_i wi(hi) / (Z R) for each legal board runout r.

R is constant because every opponent always has exactly two cards. Exact
accumulation can therefore sum unnormalized product weights over every runout and
normalize by the total accumulated mass. Fractions preserve rational equality.
Known opponents are point-mass ranges; None denotes uniform unknown holdings.

For values vi, winners W={i:vi=max_j vj}. Hero's share is 1/|W| when 0 is in W,
otherwise zero. Equity is its expectation. A hero tie means hero shares the maximum;
a tie among stronger opponents is a hero loss. All player shares are returned in
hero-then-opponent order and sum exactly to one. Compare HandValue, never physical
best-five representatives. There is one common pot; rake, side pots, betting and
action-value optimization are excluded.

Exact planning checks both terminal outcome count and visited candidate nodes
before evaluating hands. Defaults are 100,000 terminal outcomes and 100,000 nodes.
Exceeding either raises EnumerationBudgetExceeded; there is no silent truncation
or automatic Monte Carlo fallback. These are operation/count budgets, not wall-time,
weight-bit-complexity or byte-memory guarantees. Unrestricted preflop/flop range
requests may require explicit much larger budgets or explicitly requested MC.

## Correct sampling and uncertainty

Rejection mode proposes every opponent independently from its known-card-filtered
range, then rejects the entire joint if any holdings collide. Sampling later players
from only their remaining legal holdings would generally bias the intended model.
Accepted proposals follow the conditioned product distribution. Each accepted joint
is followed by a uniform without-replacement runout from the remaining deck.

The optional enumerated_joint strategy plans bounded exact legal joint weights and
samples those directly. Both paths use integer cumulative tickets derived from
rational weights, with randrange, avoiding float underflow or cumulative rounding.
Small Cartesian supports (at most 10,000 proposals) get a bounded feasibility check;
very large impossible supports may only be diagnosed as attempt-cap exhaustion.
There is no inference that low acceptance proves an empty joint support.

Seed or a private Random can be supplied, never both. With neither, a new private
unseeded RNG is used; it does not promise reproducibility. No global RNG state is
used. Default rejection attempt cap is 100 times requested samples; callers may
choose another positive cap. On exhaustion, SamplingExhausted carries an explicitly
incomplete partial result or None if zero accepted. No completed estimate is silently
returned. enumerated_joint planning has separate count/node budgets.

For iid accepted fractional shares X in [0,1], the empirical unbiased variance is
(sum X² - n*mean²)/(n-1), and standard error is sqrt(s²/n). Moment arithmetic is
rational before final float reporting. The approximate normal interval is
mean ± z*s/sqrt(n), clipped to [0,1]; it is asymptotic, not exact finite-sample
coverage. n=1 has no sample variance/SE; observed zero variance has empirical SE 0
but does not prove population certainty. In either case the normal CI is omitted.
A distribution-free Hoeffding interval mean ± sqrt(log(2/alpha)/(2n)) is always
reported, clipped to [0,1]. Confidence is configurable, default 0.95.
These intervals condition on the supplied static range model. They do not measure
opponent-model uncertainty, infer ranges from betting, or provide strategic advice.
Replay requires the same code, interpreter, input order and RNG state/seed.

## Limits and alternatives

The generic evaluator remains replaceable. Validation/sorting, Fraction aggregation,
joint planning and PokerKit's 21-subset evaluation have costs; benchmark/profile
before optimizing. Exact joint materialization is bounded but may be impractical
for broad multiway ranges. Rejection is correct but can be wasteful or incomplete
for highly conflicting support. Choose explicit enumerated_joint only within its
planning budget, or reject the request; do not change the mathematical prior to
make sampling easier. No cross-version bit-identical replay, latency target,
secure shuffle, large-scale training, full-game solver or strategic strength is
claimed. See the V0.2B validation report for actual measurements and review evidence.
