# Architecture foundation

Status: V0.2A implementation on a review branch. Card, deck and hand-evaluation
contracts exist; game-state/action and decision contracts remain future work.
Python >=3.11 aligns with the PokerKit candidate and avoids the older macOS system
interpreter. A standard setuptools `src` layout ensures tests import an installed
package. Mandatory runtime dependencies are empty. The optional `evaluation` extra pins
PokerKit 0.7.8 behind an adapter; pytest and mypy are development tools.

## Dependency direction

| Layer | May import project layers | Responsibility |
| --- | --- | --- |
| core | none | Domain values, mathematical algorithms, policy and simulator ports |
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
