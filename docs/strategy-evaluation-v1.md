# Exact strategy evaluation specification — V0.4B candidate

Committed before implementation. Units are the game's declared signed zero-sum
terminal utilities. Only two-player finite perfect-recall games are supported.
Reuse `FiniteGame`, `traverse` and inclusive 256-history/depth8/16-edge defaults.
Structural validation visits even zero-mass histories. No callback sandbox claim.

## Profile and reach

A complete behavioral profile is bound to the validated ordered partition, including
actor, selected key and ordered legal actions. Copy caller containers into immutable
tuples; accept exactly one explicit Fraction per legal action, including zero.
Reject missing/extra/duplicate keys/actions, illegal actions, floats/ints/bools,
negative probabilities or mass unequal to one. Never normalize or coerce.
A profile from another partition cannot be applied silently. Selected policies
contain information keys/actions only; full-history reach records are privileged.

At root r0=r1=rc=1. Each edge multiplies only its actor's factor; chance updates rc.
Full reach=r0*r1*rc. Opponent-only reach for i is r[1-i]; counterfactual reach is
rc*r[1-i], computed directly without division by own reach. Expected utility is
sum over terminal histories of full reach times signed utility. Terminal mass=1;
expected utilities sum to zero exactly.

## Best response and metric convention

Perfect recall supplies a consistent ordered sequence of earlier own information
sets/actions for each member. Sort responder sets by decreasing own-decision depth,
not maximum hidden-history length. At each set I, score each legal a with
sum_h_in_I rc(h)*r_opponent(h)*V(h+a). V starts after the candidate action, weights
future chance/opponent edges and uses already resolved later responder actions.
Never multiply prefix reach inside V. Pick the first declared action attaining the
exact maximum, including all-zero scores. Zero own reach must not prevent optimization.
Return a complete information-keyed deterministic policy and re-evaluate it from
root against the unchanged opponent. The root value must equal the reported BR value.
No omniscient per-history maximization is allowed.

For each player: gain=BR utility-profile utility >=0. NashConv=sum gains;
two-player zero-sum profile exploitability=NashConv/2. All outputs are Fractions.
No solving or convergence claim follows from evaluating a supplied profile.

## Independent fixtures and acceptance

Independent research oracle uses original wager-ledger/rules tables and direct
six-deal/five-line enumeration, no production traversal/reach/utility/BR/metric
helpers. Enumerate all64 pure strategies/player/opponent fixture, evaluate the
returned complete policy independently, and check deterministic ties separately.
Equilibrium a in {0,1/6,1/3}: opening bets (a,0,3a), P0 check-bet calls
(0,a+1/3,1); P1 after-check bets (1/3,0,1), opening-bet calls (0,1/3,1).
Utilities and BR utilities=(-1/18,+1/18); all gains/metrics zero.
Uniform utilities=(1/8,-1/8), BR=(1/2,5/12), gains=(3/8,13/24),
NashConv=11/12, exploitability=11/24. Derive an asymmetric fixture separately.

Test unobservable fair coin (legal0 vs clairvoyant+1), unequal chance/opponent
weights, zero-own/positive-counterfactual and zero-counterfactual sets, ties, later
responder sets, hidden-information invariance, unreachable invalid profiles,
caller mutation, invalid structure/recall and all three budget failures.
Retain1025 baseline tests, exhaustive2598960/7462 ranking, strict typing,
source/rebuilt-wheel both evaluator modes,29 build and51 browser regressions.
Standalone validation has a60-second subprocess timeout. Measure reach/utility,
BR and oracle separately: fixed warmups/repeats, raw samples, traced allocation,
whole-process RSS, source SHA/dirty status, environment and inputs. Report Fraction
bit costs and history-key costs; Kuhn timings do not establish NLHE feasibility.

## Sources and provenance

Consulted2026-12-10. Original code/derivations, no vendored paper or library code.
- [Kuhn, original rules and equilibrium](https://sites.math.rutgers.edu/~zeilberg/akherim/PokerPapers/Kuhn1951.pdf)
- [Zinkevich et al.,2007 §2 reach/expected utility](https://proceedings.neurips.cc/paper/2007/file/08d98638c6fcd194a4b1e6992063e944-Paper.pdf)
- [Johanson et al.,2011 information-set best response](https://www.cs.cmu.edu/~waugh/publications/johanson11.pdf)
- [OpenSpiel metric conventions](https://github.com/google-deepmind/open_spiel/blob/master/open_spiel/python/algorithms/exploitability.py)

No dependency adoption, CFR, training, NLHE integration or playground changes.
Package remains0.4.0a1. Candidate PR only; all eight final-head CI jobs required.
Merge, release alignment/tag/publication/deployment and V0.4C need separate approval.
Paid expenditure $0 CAD.
