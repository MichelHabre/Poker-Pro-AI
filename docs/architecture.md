# Architecture foundation

V0.4A finite-game contracts and independent Kuhn research model have final review
and publication approval as v0.4.0-alpha.1 / Python0.4.0a1. PR24 merged asd02ee10;
release alignment changes no domain code. Deployedv0.3.1 remains unchanged. No strategy/solver.
See [ADR0010](decisions/0010-finite-game-foundation.md) and [validation](validation-v0.4a.md).
The milestone history below retains the scopes in which earlier boundaries arose.

Status: V0.2A/B/C mathematical foundation completed in separate alpha.1/alpha.2/
alpha.3 prereleases. Consolidated v0.2.0 is the approved regular
release, package metadata 0.2.0; the project remains pre-1.0. V0.3A contracts/feasibility are completed (v0.3.0-alpha.1, Python 0.3.0a1).
V0.3B heads-up betting is completed as v0.3.0-alpha.2 (Python 0.3.0a2); ADR 0005 is approved.
V0.3C settlement is completed as v0.3.0-alpha.3 (Python 0.3.0a3); ADR 0006 is approved.
V0.3D complete heads-up orchestration/replay is approved as v0.3.0-alpha.4
(Python 0.3.0a4); ADR 0007 and lifecycle/replay schema 1 are approved.
V0.3E is published as alpha.5 (Python0.3.0a5); ADR0008 is approved. V0.3.0
consolidation has final technical/publication approval as the regular release,
Python0.3.0. Release preparation changes metadata/current docs only; source remains
identical to approved46107b8. See [release notes](release-notes-v0.3.0.md) and
[original consolidated validation](validation-v0.3.0.md).
No strategic intelligence is implemented.
Card/deck/evaluator and showdown-scenario contracts exist. V0.3A adds typed game-state and action contracts; strategic decision contracts remain future work.
Python >=3.11 aligns with the PokerKit candidate and avoids the older macOS system
interpreter. A standard setuptools `src` layout ensures tests import an installed
package. Mandatory runtime dependencies are empty. The optional `evaluation` extra pins
PokerKit 0.7.8 behind an adapter; pytest and mypy are development tools.

## Dependency direction

| Layer | May import project layers | Responsibility |
| --- | --- | --- |
| core | none | Domain values, mathematics, finite-game contracts/traversal and simulator ports |
| research | core | Concrete bounded games and independent mathematical validation |
| adapters | core | Parse inputs and wrap external simulation providers |
| training | core, adapters | Seeded experiments, self-play, evaluation |
| api | core, adapters | Application orchestration, schema validation, serialization |
| interfaces | api | Presentation and user interaction |

Sibling modules within a layer may cooperate; cross-layer imports must follow the
table. Third-party imports in core are forbidden. Architecture tests enforce static
imports; dynamic imports are prohibited as a workaround and require code review.
No framework, server, persistence layer, or plugin system is needed yet.

## Proposed data flow (not implemented)

Offline hand input -> adapter -> validated domain state -> decision engine -> typed
result -> API -> presentation. Training uses the same core through a simulation
adapter. The core will define ports; outside layers provide implementations.

Before game implementation, specify a versioned observation and decision schema:
card encoding, seat order, button, blinds/antes, chip unit, public history, acting
player, legal actions, and explicit raise-to semantics. Results must state method,
assumptions and uncertainty. Reject malformed or inconsistent states. Keep complete
simulation state distinct from an actor's information set to prevent card leakage.

## Validation and reproducibility

Future rule tests must use hand-worked fixtures, independent outcome checks, and
chip conservation, including side pots and incomplete all-in raises. Solver work
starts with tractable games whose solutions can be independently checked. NLHE
performance must never be inferred from success on toy games.

Experiments must record source revision, exact dependencies, platform/interpreter,
configuration, seeds, input hashes, stopping criteria and evaluation method. Control
card dealing explicitly; a local seed does not prove a library avoids global RNG.
No concurrency or performance claims until profiling establishes a need.

## V0.2A card and evaluation boundary

`core.cards` owns immutable slotted Card values with codes 0–51, rank/suit enums,
strict ASCII serialization, duplicate validation and the 1,326/169 preflop partition.
`core.deck` owns a finite draw sequence, exclusions, atomic removal/draw validation,
and explicit local RNG use. This small PP layer deliberately excludes PokerKit's
unknown cards and permissive parsing; it does not implement betting or hand ranking.

`core.evaluation.HandEvaluator` is a structural protocol returning `EvaluatedHand`.
The `adapters.pokerkit_evaluator.PokerKitEvaluator` implementation uses PokerKit's
standard high-hand lookup and best-five selection. Only PP types cross the port.
`HandValue` compares (category, rank tiebreakers), with larger values stronger and
suits ignored. Compare `.value` to detect hand ties; best-five physical cards can
differ between tied players. Output value records are trusted evaluator products,
not independent validators for arbitrary caller-constructed comparison keys.

Card order, identifiers and serialization are version-1 local contracts, not an API
or a complete game-state schema. Future interfaces must preserve these semantics or
supply explicit conversion. Evaluation accepts exactly five or seven distinct known
cards, uses the strongest five without hole-card constraints (standard Hold'em),
and does not implement Omaha, short-deck, jokers, lowball, payouts or split-pot
allocation. Deterministic tied-subset selection is an implementation convention;
physical suit/code ordering never affects hand strength.

Details, measured validation and limits: [V0.2A report](validation-v0.2a.md).


## V0.2B probability and equity boundary

`core.probability` implements exact combinatorial and without-replacement event
probabilities. `core.ranges` owns static normalized physical holdings and explicit
class-weight conventions. `core.equity` injects the existing HandEvaluator, conditions
independent priors jointly on legal holdings, and returns one-common-pot showdown
shares with exact rational or Monte Carlo uncertainty metadata. No betting simulator,
state machine, concrete evaluator, action selection or external input service is
needed. Monte Carlo uses private/injected randomness; exact and joint planning have
explicit budgets and sampling has an attempt cap.

See [ADR 0002](decisions/0002-showdown-equity.md) for derivations, assumptions and
sampling correctness, and [V0.2B validation](validation-v0.2b.md) for measured results.
The approved sequence is V0.2B probability/equity, V0.2C expected value/pot odds,
then V0.3 simulator and typed game-state contracts. Equity before simulation is
possible because final board/holdings comparison does not depend on betting history.

## V0.2C expected-value boundary

`core.expected_value` owns exact discrete integer-chip outcome distributions and
rational affine probability models. `core.decision_math` defines explicit terminal
call/bet/check assumptions and two-player metrics; no betting legality or strategy.
`core.equity_value` consumes precomputed EquityResult through a source-preserving
view, without invoking an evaluator. Fractional shares, exact versus sampled method,
incomplete status and fixed-coefficient sampling uncertainty remain explicit.

The decision reference starts now; prior contributions are sunk. Caller-supplied
conditional called equity and response probabilities are separate from check equity
and behavioral inference. Common-pot valuation does not model unequal-contribution
side pots. See [ADR 0003](decisions/0003-decision-mathematics.md) and the
[V0.2C validation report](validation-v0.2c.md). V0.2C publication received final approval;
consolidated v0.2.0 received final publication approval; V0.3A received final technical/publication approval. No previous evaluator,
probability, range or equity implementation is changed.

## Consolidation compatibility boundary

V0.2.0 consolidation adds integration regressions and distribution validation, not new
mathematics. All production modules and public contracts are unchanged from
alpha.3. Core-only wheel installation requires no PokerKit; the optional evaluation
extra retains its pin and adapter port. The source manifest includes validation
references, scripts, documentation and notices so a source archive retains the
reproducibility inputs. See [consolidated validation](validation-v0.2.0.md).


## V0.3A snapshot and observation boundary (historical alpha.1 scope)

`core.game_config` owns typed stable PlayerId/SeatId, occupied-seat ordering, blind
positions, initial stacks and rules/schema identifiers. Structural limits are 2–9
players and signed-64-bit-positive total chip supply, not simulation capabilities.
`core.game_actions` separates incremental call/bet amounts from total-street raise-to,
future revision-checked requests/legal bounds, public events and fixed error codes.
All-in is derived from stack exhaustion, never a second action representation.

`core.game_state` owns frozen slotted post-deal/pre-settlement value objects:
PlayerState, PrivatePlayerState, TableState, SimulatorState, PublicGameState and
PlayerObservation. TableState holds public board/contributions/history; configuration
owns starting stacks/button/blinds. Pot escrow and all-in flags are derived. Terminal
snapshots hold a reason and last round, not invented payouts. Full 52-card partitions
and burn counts are validated in privileged snapshots; future board is only in the
private undealt sequence, never a second board field.

`observe` revalidates and selects TableState, explicitly exposed showdown hands and
exactly the observer's hole cards. Immutable public value objects can be shared;
no omniscient object, private opponent, burned card, deck/RNG/seed or arbitrary text
payload is nested in the observation. Dataclass/repr projections are tested under
hidden-card/seed changes. Omniscient repr redacts private fields, but generic
omniscient serialization is privileged and intentionally not a public serializer.
No API or wire service is introduced; schema 1 records are Python value contracts.

Validation proves structural consistency, identities, phases, duplicate-free cards
and pre-settlement chip conservation. It does not prove reachability, action order,
minimum raises, reopened rights, round closure, contribution/history reconstruction,
pot eligibility or payouts. actor=None permits an inter-street/runout boundary.
V0.3B/C/D must add reviewed transition metadata/system events and settlement ledgers;
public betting history alone is not a deterministic replay log. Existing one-common-
pot EquityResult cannot be reinterpreted as a side-pot payout value.

The proposed Simulator protocol describes privileged initialization from an explicit
Deck-generated sequence, future legal actions and transitions. No concrete production
implementation existed in alpha.1; current full-hand execution is described below.
Future policies receive only PlayerObservation. The isolated
research scripts import PokerKit directly without production cross-layer coupling;
[ADR 0004](decisions/0004-simulator-feasibility.md) records two demonstrated convention
mismatches and RNG/branching adoption gates. [Rules](game-rules-v1.md) and
[validation](validation-v0.3a.md) distinguish contracts, prototypes and future work.


## V0.3A owner-reviewed release boundary

The gated hybrid in ADR 0004 is approved for further investigation only, not
production adoption. PP retains rules, contracts, observation/accounting semantics
and reproducibility ownership. PokerKit remains approved only for hand evaluation.
All adoption gates remain: short-BB and multiple odd-chip behavior, global RNG and
concurrency, stable mapping of players/seats/actions/state/history, atomic rejection,
hidden-information isolation, deterministic replay and future branching/training
suitability. No silent rule changes or production global patches/save-restore.
If a clean adapter cannot pass the gates, consider another provider or a narrowly
justified independent implementation. No such resolution is implemented by this
release. See [V0.3B prerequisites](roadmap.md#v03b-prerequisites--authorized-bounded-resolution).


## V0.3B PP-owned per-street betting boundary (historical alpha.2 scope)

[ADR 0005](decisions/0005-betting-engine.md) documents evidence supporting the
explicitly authorized independent heads-up betting fallback. PokerKit remains only
an optional evaluator and research comparator; no full simulator adoption occurs.

`betting_rules` owns scalar integer rights formulas and a private HU street reducer.
`betting_state` owns schema-2 BettingState/RoundInfo, per-player WagerMark, typed
refund/posting/result/observation records. `betting` initializes from an explicit
52-card tuple and exposes open_round, legal_actions, apply_action and observe_betting.
All three use only stdlib and existing core contracts. No RNG, I/O or third-party
state in production betting. Stable configured seat order is retained for both HU
button positions; no upstream indices or ambiguous action amounts cross a boundary.

Schema 2 is composition, not a replacement: authoritative live money/cards remain
in schema-1 SimulatorState/TableState. RoundInfo stores only rights/response metadata;
highest wager, nominal bring-in, actor and completion are derived/cross-checked.
Historical public origin is shared immutable provenance, not a second writable
live table. Action events plus explicit refund events audit spending and normalized
contributions. Full/short raise increments and per-player wager levels determine
reopening. The response queue preserves the BB option even when money is equal.

Current-street legality/reachability is replay-audited from origin on construction,
validation and public calls. An imported postflop origin is trusted for PRIOR
street/deal provenance: two live players, normalized equal prior totals, zero new
street contributions and valid physical snapshot are checked, not whole-hand history.
Initialization posts blinds and deals two clockwise rounds, but open_round does not
burn/deal/automatically progress. No full Simulator protocol implementation, payout,
side-pot construction, winner selection or complete replay serialization is supplied.
Closed early streets await external advance/runout; closed river/fold is terminal
awaiting settlement. No artificial nominal call/refund or raise versus all-in players.

observe_betting projects the existing safe observation plus immutable public
RoundInfo/refunds and actor-only legal descriptors. No origin or privileged snapshot
is nested in a policy view. Illegal requests return only fixed codes; rejected
inputs and sibling branches remain unchanged. Shared card/deck/origin values are
immutable. No full concurrent orchestration claim follows from pure threaded tests.

Audit replay and tuple history growth make per-transition validation O(street
history) and long-path repeated audit cost quadratic in action count. Benchmarks
explicitly measure 2/10/50/90-action parents and retained branches. This is a known
training-readiness limitation, not hidden behind constant-time claims. No premature
cache/optimization is added; V0.3E must review efficient trusted-state validation,
resource budgets and tree memory before training. Scalar multiway reopening tests
do not expose multiway runtime. See [V0.3B report](validation-v0.3b.md).


## V0.3C settlement boundary (completed, alpha.3 prerelease)

Three new standard-library core modules: settlement_types (immutable accounting/
ledger contracts), settlement (layers, eligibility, evaluator-port winner selection,
split/odd-chip awards and safe observations), settlement_integration (validated
heads-up terminal BettingState -> distinct SettledBettingState). No concrete
PokerKit import, duplicate evaluator, network or mutable bankroll application.

[ADR 0006](decisions/0006-settlement-accounting.md) specifies separate settlement
schema 1; game schema 1 and betting schema 2 remain unchanged. Final balances cannot
be forced into TableState's pre-settlement stack+net-contribution invariant.
Participant recorded old refunds document covered gross wagers, never new receipts;
postflop provenance is explicitly incomplete. Result totals/entries are derived
or cross-checked against net escrow, eligibility, ranks and exact split allocations.

Showdown uses actual HandValue comparisons per pot, never estimated common-pot
equity. Evaluate each required hand once; validate result shape/card membership,
trust evaluator semantics behind retained independent mathematical tests. Privileged
rank evidence is repr-redacted; public financial observations contain only board,
exposed winners/prior legitimate exposures and selected immutable payout data.
No losing/folded private hands, deck/burns/seed/evaluator debug state is projected.

Repeat settlement is deterministic calculation of absolute balances, with no additive
apply-payout API. Already-settled wrapper inputs are rejected. Future orchestration
must introduce unique hand/application identity before mutable bankroll integration.
General 2–9-player accounting fixtures do not execute multiway betting or prove
history reachability. The historical alpha.3 release has no automatic streets or
full-hand replay; alpha.4 below adds them. Neither establishes training readiness.
See [historical validation](validation-v0.3c.md).


V0.3C final approval establishes ADR 0006 within its bounded scope, Python 0.3.0a3.
The existing privileged exception path suppresses displayed evaluator chaining but
may retain Python exception context internally. Future policy-facing adapters must
return sanitized selected error records rather than raw exceptions or chains.
[Proposed V0.3D requirements](roadmap.md#proposed-v03d-requirements--planning-only)
include full lifecycle/hand identity/cross-street refunds/replay and public provenance
completeness. These historical design gates are resolved within the approved
V0.3D scope below; mutable external bankroll application remains out of scope.


## V0.3D complete heads-up envelope (completed, alpha.4 prerelease)

Three new standard-library core modules: hand_types (schema1 identities/bound commands,
typed event histories and selected outcomes/views), hand_engine (atomic initialization,
progression, settlement, complete refunds and cached-evidence reachability audit),
hand_replay (bounded deterministic whitelist JSON and actual evaluator-based replay).
[ADR0007](decisions/0007-full-hand-replay.md), [lifecycle](lifecycle-v1.md) and
[format](replay-format-v1.md) document compatibility, logical/stable stages and limits.

Normal full-hand execution derives new street origins from its previous state; it
never imports trusted externally prepared postflop snapshots. Lower-level trusted
interfaces remain unchanged. Cumulative refunds are carried and verified against gross
posted/action spending before completeness is asserted. Final absolute balances remain
in the settlement ledger rather than overwriting pre-settlement table invariants.

PublicHandView excludes all unrevealed holes and privileged events; HandObservation
adds exactly own cards and actor legal descriptors. HandOutcome/ObservationOutcome/
PublicOutcome/ReplayOutcome/SerializedOutcome failures contain fixed enums, never
privileged exception objects/context. Replay JSON is explicitly private, while
selected public/player serializers whitelist their safe object graphs. Immutable
values/redacted repr are not a security sandbox or authentication mechanism.

Caller-owned HandId and public-choice/fork-path bindings prevent stale/cross-hand/
incompatible-sibling requests without hidden-derived IDs. A new settled lifecycle
rejects actions/forks; there is no additive bankroll application. Full-hand audit uses
captured evaluator outputs for structure/provenance, not semantic reevaluation;
untrusted replay must run actual compatible evaluation and compare all evidence.

Existing per-street audit is O(history). Reconstructing the full path can be quadratic
per orchestration call and cumulative calls potentially cubic; tuple history copies
also grow. [Measurements](validation-v0.3d.md) and future V0.3E gates preserve this
limitation. No broad performance redesign, strategy/training or multiway execution.


## V0.3E completed — inherited provenance without changing rules

[ADR0008](decisions/0008-trusted-execution.md) selects an engine-owned capability
boundary after reproduced baseline/profiling. TrustedHandEngine issues immutable
opaque handles at initialization or verified actual replay; snapshots, parsed records,
foreign owners and dataclass replacement do not acquire trusted privileges. Python
introspection/private object mutation are not sandboxed. No global registry/cache.

Actions reuse _take and all existing betting/physical/settlement checks, inheriting
full-hand reachability from the issued parent instead of reconstructing the entire
prefix. HandEngine remains fully audited. Shared private selected-view and bounded
codec extractions retain defaults and schemas. Final-only replay reevaluates and
compares all evidence; reference replay retains every stable state. Neither claims
authentication or substitutes cached ranks for actual semantic verification.

DecisionInformation1 retains legitimate exact observation/action recall, excludes
operational IDs/metadata/hidden cards and does not implement abstraction or policies.
See [contract](information-set-v1.md), [validation](validation-v0.3e.md) and
[readiness matrix](training-readiness-v0.3e.md). Trusted transitions still replay the
current street and scan/copy histories/hash bytes: O(n) per transition/quadratic paths
remain. No evaluator optimization, multiway betting, CFR/training or interface.
Final technical approval establishes ADR0008 and DecisionInformation1 within their
bounded scope; alpha.5 uses Python0.3.0a5. Consolidation review/validation is now
separately authorized without production changes;
no V0.3F/V0.4 implementation. See [review](review-v0.3.0.md).

## V0.3.0 approved consolidated simulator

Production and public contracts are byte-identical to alpha.5; this milestone adds
cross-module tests, bounded revalidation and coherent current documentation, not
another poker engine. [Review](review-v0.3.0.md) confirms acyclic dependency direction,
standard-library core, optional evaluator, shared audited/trusted lifecycle, selected
information boundaries and versioned composition. Common-pot equity/assumption-based
terminal EV are explicitly distinct from integer contribution-layer settlement and
whole-hand profit. No policy infers private opponents or action recommendations.

Both replay contracts and exact DecisionInformation1 remain unchanged. Expanded
historical evidence remains separate from consolidation reruns. Readiness is not
upgraded; no strategy/training/production-certification claim. Final approval covers
PR #19 merge365782c and separate version0.3.0 preparation using the preserved
[inventory](version-alignment-v0.3.0.md). Official release records exact final-main/
tag CI. No UI/API/hosting or V0.4 implementation occurred during that historical
publication. The subsequently completed V0.3F v0.3.1 release is described below.

## V0.3F v0.3.1 browser application

See [ADR0009](decisions/0009-browser-playground.md) and
[protocol1](playground-protocol-v1.md). TypeScript HTML/CSS -> one correlated worker
-> optional api/playground.py -> unchanged TrustedHandEngine/PokerKitEvaluator.
Audited HandEngine reconstructs actual replay and selected observation references.
Scripted demos live in adapters and see selected actor observations only. All
legality, transitions, dealing, ranking, refunds and payouts remain Python-owned.
No mandatory dependency, browser import or I/O enters core. Private states/handles
never enter ordinary JSON. Explicit research inspection is separate; no hostile
visitor isolation claim. See [information boundary](playground-information-boundaries.md).

Build tools vendor pinned runtime/wheels/notices with SHA256, serve relative
repository-subpath assets and require no external backend. Browser Python3.12.7
is distinct from supported native3.11–3.13. Resource caps and cancellation are
application controls. Static deployment workflow is manual exact-release-revision
preparation only; no Pages settings/public deployment performed. Package0.3.1
alignment changes metadata and actual reference digests, not core rules/evaluation.
ADR0009 is accepted. See release-notes-v0.3.1.md for release validation.


## V0.4A completed — finite histories and exact Kuhn

`core.extensive_game` is stdlib-only: frozen typed chance/player/terminal nodes,
exact Fraction chance mass and zero-sum utilities, a generic immutable/hashable-state
port, and iterative deterministic bounded traversal. Histories retain edge sequences;
equal states on distinct sibling histories are not deduplicated. Current-path cycles
fail explicitly, as do inclusive node/depth/edge budget overruns. Zero-weight chance
edges remain structurally visible. Actor/action consistency and prior own
information-set/action sequences are checked across each partition.

`research.kuhn` owns the privileged two-card state and a distinct selected
KuhnInformation containing only actor, own rank and ordered public actions.
`research.kuhn_reference` imports no production model, contract or utility helper;
its rules table, per-player contribution/payout arithmetic and prefix-based recall
check are independent. `research.kuhn_validation` compares every production history
against that oracle. Research -> core is allowed; reverse imports remain forbidden
and tested. All ship in source archives/wheels; research is not a training layer.

The existing DecisionInformation1/NLHE recall argument is unchanged; a complete Kuhn
recall check does not prove full NLHE recall or training feasibility. Budgets constrain
finite enumeration, not malicious/blocked callbacks or universal memory use. State
immutability/equality and pure terminating provider transitions are explicit port
obligations. No game solving, strategy utility, best response, exploitability, CFR,
self-play or abstraction. Future behavioral profile/reach requirements are specified
in ADR0010 for separately approved V0.4B. No frontend, rules, locks or deployment change.


## V0.4B candidate — exact evaluation, independent of NLHE

`core.strategy_evaluation` consumes existing validated `FiniteGame` histories,
binds immutable complete profiles to selected partitions and evaluates exact
reach/utility. Reverse own-decision-depth information-set BR uses counterfactual
prefix mass and continuation values without duplicate prefix factors; returned
selected policies are re-evaluated from root. Privileged reach diagnostics remain
separate. Metrics use NashConv=sum unilateral gains, exploitability=NashConv/2.

`research.kuhn_profiles` translates supplied fixtures; `kuhn_strategy_reference`
uses direct ledger enumeration without core evaluation imports; the research
validator compares640 values/ten maxima/ten attained returned policies. No reverse
core->research import, new dependency, NLHE integration or frontend behavior change.
See [proposed ADR0011](decisions/0011-exact-strategy-evaluation.md),
[specification](strategy-evaluation-v1.md), [validation](validation-v0.4b.md).
Candidate only; published package0.4.0a1, deployedv0.3.1 unchanged. No solver/CFR/
training/convergence/strategic-strength claim. Merge/publication require review.
