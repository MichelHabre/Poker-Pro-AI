# Architecture foundation

Status: V0.1 scaffold. Package boundaries exist; game and decision contracts do not.
Python >=3.11 aligns with the PokerKit candidate and avoids the older macOS system
interpreter. A standard setuptools `src` layout ensures tests import an installed
package. Runtime dependencies are empty; pytest and mypy are development tools.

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
