# ADR 0010 — Exact finite-game foundation

Status: accepted by final owner approval after independent review of PR24 at0d0d8ee;
merged asd02ee10. Approved prereleasev0.4.0-alpha.1 / Python0.4.0a1. The original
specification below was committed before code; its historical candidate gate is
superseded only by the final publication record at the end.
ADR0001–0009 already exist; no existing number is reused.

## Decision and alternatives

Put stdlib-only, immutable finite two-player zero-sum node contracts and bounded
history traversal in `core.extensive_game`. Add a `research` package under
`src/poker_pro_ai/research` for the concrete Kuhn model and an independent reference.
Research may import core, never the reverse. This installs the reproducible model
with wheels without making it part of NLHE, training, adapters or the playground.
No OpenSpiel/dependency or duplicated NLHE rules are needed for this 55-node game.
Independent rules tables deliberately duplicate the tiny mathematical specification,
not production implementation helpers. No strategy evaluation or solver is included.

## Contract v1

Players are exact integers 0 and 1 (human Player1/2). Actions and information-set
identifiers are nonempty strings, ordered in immutable tuples. Chance edges carry
unique action labels and exact `Fraction` probabilities >=0 summing exactly to1.
Zero-weight edges remain in structural traversal. Player nodes have an actor, a
selected information-set key and nonempty unique actions. Terminal nodes have two
exact rational utilities summing to0. Frozen value objects reject lists, bools,
floats, invalid actors, empty/duplicate labels and malformed distributions rather
than coercing or normalizing. State values must be immutable and hashable; the
protocol supplies root, node and pure transition operations. Implementers own state
reachability, transition purity and state equality; Python is not a hostile sandbox.

A history is the root-relative tuple of edge labels, not its reached state. Traversal
is deterministic depth-first preorder, following declared tuple order, and records
all histories separately even when states compare equal on different paths. Equal
state on the current ancestor path is a cycle and raises a validation error. This
requires state equality to capture transition-relevant progress. No global visited
set/pruning. Node, depth and per-node outgoing-edge budgets are inclusive; exceeding
any raises an explicit budget error with no partial successful result. Defaults and
all validation runs:256 nodes,depth8,16 edges/node. Iterative traversal avoids Python
recursion depth as an implicit cap. Callbacks must terminate; standalone execution
has a separate60-second process timeout (node budgets are not a time/memory sandbox).

Validation checks information-set actor/legal-action consistency globally and compares
ordered prior own information-set/action pairs at every member for perfect recall.
Keys must include player identity to avoid accidental cross-player collisions. Generic
checks cannot prove that arbitrary keys exclude hidden data; Kuhn has independent
full-tree partition and visibility tests. A structurally valid tree is not a solver.

## Kuhn rules and exact acceptance

J<Q<K. Root declares six ordered unequal deals in J,Q,K lexicographic order, each
1/6. Each antes1; Player1 opens; bet1, no raises. Public actions check/bet/call/fold.
Legal prefixes: empty(check,bet), check(check,bet), bet(call,fold),
check-bet(call,fold). Actors0,1,1,0 respectively. Five terminal lines are
check-check, bet-call, bet-fold, check-bet-call, check-bet-fold.
Net utility relative to pre-ante balances: showdown winner+1 after checks,+2 after
called bet; bettor+1 after fold; loser opposite. No ties with distinct ranks.
The selected key contains only acting player, own rank and ordered public actions;
no joint deal/opponent card, operational identity, source or RNG. Privileged states
and traversal records must never be supplied as selected observations.

Expected full tree:55 histories=1 chance+24 player+30 terminal;54 edges;depth4.
12 information sets (6/player),2 histories each. Compare every record against a
separate rules table, independent contribution/payout arithmetic and independently
constructed key/partition; compare own remembered sequences independently. Tests
cover adversarial contracts, recall loss, hidden/visible changes, cycle vs transposition,
immutability, illegal actions and exact budget boundaries. Standalone validation
records source SHA/dirty state, environment, elapsed and tracemalloc peak, no RNG,
failed cases and complete counts under the60-second timeout.

## Future V0.4B requirements, not implemented

Behavioral profiles must map each information set to one exact legal-action
probability distribution, consistent across all members, including unreachable sets.
Expected utility sums terminal net utility weighted by complete history reach.
Track own-player, opponent and chance reach separately; counterfactual opponent
reach includes chance but excludes the acting player's own prior probabilities.
Zero-probability paths still require structural/legal validation. Best response must
choose consistently at the information-set level, not omnisciently per hidden state.
Specify zero-reach behavior, exploitability conventions and independent strategy/value
fixtures before implementation. Published first-player equilibrium value -1/18 chip
is a later validation reference, not a value computed or solved in V0.4A.

## Sources and provenance

Original project code only; no third-party implementation or paper content vendored.
Project license remains undecided. Bibliographic links are not redistribution grants.
Consulted2026-12-10:

- [Kuhn, A Simplified Two-Person Poker (1950/1951), pp97–104](https://sites.math.rutgers.edu/~zeilberg/akherim/PokerPapers/Kuhn1951.pdf): rules/payoffs and published game value; ranks1,2,3 renamedJ,Q,K without changing ordering.
- [Zinkevich et al., 2007, §2](https://proceedings.neurips.cc/paper/2007/file/08d98638c6fcd194a4b1e6992063e944-Paper.pdf): extensive histories, information partitions, perfect recall, behavioral/reach definitions. No CFR implementation imported.
- [Osborne and Rubinstein, A Course in Game Theory, author site](https://www.economics.utoronto.ca/osborne/cgt/index.html): foundation/reference for extensive imperfect-information games; no book/code copied.

## Scope and publication gates

Candidate branch only; preserve package0.3.1 and deployedv0.3.1. Later proposed
v0.4.0-alpha.1/Python0.4.0a1 needs separate release preparation approval.
No policy, expected-strategy utility, best response, exploitability, CFR, self-play,
training, optimization, NLHE abstraction or frontend changes. Retain908 baseline,
exhaustive ranking, strict types, wheel/source and browser regressions. Eight final-head
CI jobs must pass; open PR and stop for review. No merge/tag/release/deployment.
Paid expenditure must remain $0 CAD; existing readiness limitations are preserved.


## Final publication approval

PR24 approved at0d0d8ee merged asd02ee10, preserving all eight commits. A separate
release-alignment PR handles Python0.4.0a1 metadata/assertions, current reference,
alpha-compatible build regression and docs only. Domain contracts, Kuhn and independent
reference remain unchanged. Final-head CI, final-main CI, annotated alpha.1 and tag
CI precede the approved GitHub prerelease; see [release validation](../release-validation-v0.4a.md)
and official release for completion IDs. No deployment, registry or V0.4B approval.
