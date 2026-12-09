# ADR 0007 — Immutable heads-up orchestration and verified replay

Status: approved for V0.3D, v0.3.0-alpha.4 (Python 0.3.0a4).
Owner final technical/publication approval covers PR #15 head 7c69a04, merged as
57d0553, and separately validated release preparation. Base alpha.3 0d2acd4 and
all prior schemas/rules remain preserved. No V0.3E/0.4 implementation authority.

## Specification before production orchestration

Compose existing schema-1 GameConfig/physical snapshots, schema-2 BettingState and
schema-1 settlement. Keep nlhe-cash-v1 and all prior production semantics unchanged.
Only two occupied seats execute. General2–9-player settlement remains separate math.
A new full-hand schema1 envelope stores explicit initial config/deck, caller-owned
HandId(namespace,value), metadata, accepted commands, typed system events and current
betting/settlement values. No mutable authoritative duplicate balances or bankroll.

Public calls return either immutable state/view or a fixed safe error enum; never
raw privileged exceptions, tracebacks/context chains. Dataclass immutability is not
a Python security sandbox. Privileged data/replay serialization is not a policy view.

Commands bind HandId, full-hand revision and SHA256 of public config/hand identity/
accepted action+fork path. No deck, private seed, card-derived identifier or hidden
rank enters this binding. Explicit caller-owned branch labels distinguish sibling
forks; callers allocate unique labels for distinct siblings and unique hand values
within their session namespace. Identical public paths have identical bindings;
this is state binding, not authentication or a global identity registry.

Initialize via existing betting initializer from explicit52-card tuple or existing
Deck with private seeded/injected Random. Persist the explicit deck, not just seed.
Record initial blind/hole/refund evidence. Advance until next real decision or final
settlement. Close rounds, burn/deal3/1/1 cards, reset street commitments, preserve total
contributions/history and derive the next open_round origin internally. Never import
external postflop state into normal full-hand execution. No fabricated checks versus
all-in; existing betting metadata determines remaining responses and closes runouts.
Logical init/closure/deal/runout/terminal/exposure/settlement stages are events inside
an atomic public operation; intermediate half-dealt snapshots are not exposed.

Full-hand revision counts accepted public+privileged lifecycle events; betting revision
retains its existing action/origin semantics and increments at each new street. Record
both explicitly through typed events; refund provenance keeps its original betting
revision plus full event position. Rejections change neither state nor event history.
All automatic card transitions construct validated52-card partitions. Fold deals no
more cards; complete showdown consumes4 holes+3 burns+5 board, leaves40 undealt.

Accumulate each current-street refund suffix exactly once, including blind normalization.
At terminal derive Participant recorded_returns from the complete accumulated ledger;
verify gross=posted+actual action spending, net+old returns=gross and remaining+net=
starting per player. Only then call existing settle with completeness true. Final
absolute ledger stays separate from pre-settlement snapshot; no additive application.
Future mutable external bankrolls require once-only application keyed by HandId plus
chosen authoritative branch; this milestone implements no such service.

## Replay and compatibility

Replay schema1 standard-library JSON stores version/rules/config, explicit initial
HandId/deck, caller-attested source revision/runtime/evaluator identity/configuration/
dependency versions, accepted bound action/fork commands and full system-event/evaluation
evidence. Recompute all system events; never execute serialized instructions or pickle.
Compare the entire reconstructed evidence and final settlement; evaluator identity
mismatch is unsupported compatibility, distinct from replay mismatch or evaluation
failure. Partial replay is explicit and opt-in; complete replay rejects truncation.
Recorded evaluator results are used only to audit an already immutable state without
re-running the external evaluator. Actual replay uses the injected evaluator and
compares both its evidence and generated events. Port semantic correctness remains
covered by prior mathematical validation, not a new duplicated evaluator.

Bound command/event counts, JSON bytes/nodes/depth/string/integer parsing. These are
resource/interchange caps, not absolute RSS guarantees or poker rules; reject budget
exhaustion, never fabricate a hand end. Canonical deterministic JSON uses a fixed type/
enum whitelist and exact fields; unknown schemas/types/rules rejected. Recorded source
revision is provenance, not an assertion that all different source revisions are
incompatible. Replay portability requires compatible schemas/rules/evaluator semantics
and explicit inputs. Evidence comparison detects altered records against their retained
counterparts; it is not cryptographic authentication against coherent replacement of
an entire document. Caller-owned metadata/identity claims require external attestation.

Public views whitelist own cards, public table/actions/refunds/legal bounds/lifecycle,
winning exposures and selected final ledger. Privileged hole/burn/deck/seed/evaluation
records and replay metadata never flow into them. Full refund completeness is public.
No strategy/training/optimization/API/website or multiway betting. Existing evaluator
and O(history) betting-audit candidates remain V0.3E questions; measure this layer too.
