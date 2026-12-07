# Architecture foundation

Status: V0.2A/B/C mathematical foundation completed in separate alpha.1/alpha.2/
alpha.3 prereleases. Consolidated v0.2.0 is the approved regular
release, package metadata 0.2.0; the project remains pre-1.0 and V0.3 requires approval.
No strategic intelligence is implemented.
Card/deck/evaluator and showdown-scenario contracts exist. Full typed game-state,
action and strategic decision contracts remain future work.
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
consolidated v0.2.0 received final publication approval; V0.3 requires separate approval. No previous evaluator,
probability, range or equity implementation is changed.

## Consolidation compatibility boundary

V0.2.0 consolidation adds integration regressions and distribution validation, not new
mathematics. All production modules and public contracts are unchanged from
alpha.3. Core-only wheel installation requires no PokerKit; the optional evaluation
extra retains its pin and adapter port. The source manifest includes validation
references, scripts, documentation and notices so a source archive retains the
reproducibility inputs. See [consolidated validation](validation-v0.2.0.md).
