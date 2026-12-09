# V0.3D — Complete Simulation & Deterministic Replay

Date:2026-12-08. Status: authorized implementation/local validation and PR publication
only; not merged/released. Branch feature/v0.3d-complete-simulation from validated
alpha.3 0d2acd496e3bd4f76d7163a61ffc106eaa395eda. Package stays0.3.0a3; intended
v0.3.0-alpha.4 / Python0.3.0a4 requires final approval. No V0.3E or V0.4 work.

## Architecture and supported runtime

[ADR0007](decisions/0007-full-hand-replay.md) was committed before production
orchestration (2c80dc8). [Lifecycle/event specification](lifecycle-v1.md) and
[replay format/compatibility](replay-format-v1.md) document logical stages and schemas.
Three new standard-library core modules hand_types/hand_engine/hand_replay compose
unchanged GameConfig/physical schema1, BettingState schema2 and settlement schema1.
All previously published production files, ADRs0004–0006, reports, mathematical
references and raw artifacts remain byte-identical. Rules nlhe-cash-v1 original
text is preserved as a verbatim prefix; only lifecycle/provenance clarifications append.

Executable scope: exactly two occupied seats, standard cash NLHE, one52-card deck/
board, zero rake, configurable positive integer stacks/blinds, default100BB, supply
<=2^63-1, stable PlayerId/SeatId. Reject multiway configurations explicitly. Existing
2–9-player settlement mathematics remains available without multiway betting.

FullHand schema1 holds explicit initial inputs, caller identity, accepted commands,
private/public event evidence, current betting state, complete refunds and separate
absolute settlement. Stable external states await an action or are settled; init,
closed street, burn/deal, runout, terminal-awaiting-settlement and exposure are typed
events inside atomic calls. Failures publish no tentative action, revision, events
or balance updates. Existing evaluator side effects remain outside immutable state.

## Identity, requests, automatic execution and refunds

HandId(namespace,value) is allocated by the caller, not derived from private cards,
seed or deck hashes. Different independent hands need distinct values; no global
allocator/registry is implicit. Fork labels are caller-owned; identical labels on
the same path identify the same hypothetical branch, while distinct sibling labels
or accepted actions yield different bindings even at identical revision numbers.
StateBinding includes HandId, full revision and SHA256(public config+identity+
accepted choices/fork path). No hidden values enter the digest. Revisions count
all accepted lifecycle events; lower betting revision retains its own action/origin
semantics. ActionEvent.sequence remains public betting actions only. Refunds retain
round/player/amount/lower revision and their unique full event position. Wrong-hand,
stale, incompatible-sibling, wrong-actor and illegal requests reject atomically.

Initialize from explicit tuple or existing Deck with caller-private seed/injected
Random; global RNG unchanged. Preserve actual initial deck, source/runtime/evaluator
metadata and private seed if supplied. Post min(stack,blind), record normal/short
blinds and alternating HU hole deals. If no meaningful response remains, automatic
runout settles directly; otherwise retain real call/fold responses. No fake checks.

After closed preflop/flop/turn, derive next origin internally from the preceding
validated state, reset street contributions, preserve total/history/private hands,
burn one and deal3/1/1 board. Reuse existing open_round and legality; no new betting
algorithm. Every physical snapshot validates52 distinct cards with required burn/
board counts. Fold stops future dealing; full showdown leaves40 undealt cards.
Normal execution does not rely on caller-prepared trusted postflop imports; lower
interfaces remain available separately without a complete-provenance claim.

Each newly added ChipReturn suffix is accumulated once, including initial blind
normalization and earlier streets. Before settlement verify for each player:
gross actual posting+action spending = net contributions+all previous returns;
remaining+net=starting. Only then supply cumulative recorded_returns and complete
provenance to existing settle. Old returns are already included in remaining stacks;
never add them to new escrow or credit them twice. Active completeness covers the
accepted prefix; final completeness covers the entire hand.

Fold settlement never invokes evaluation or reveals additional cards. Showdown uses
injected HandEvaluator, exact pot eligibility/integer odd-chip conventions and required
winning/prior exposed hands. Final absolute ledger remains separate from pre-settlement
TableState; exact final supply/zero-sum profits hold. Settled lifecycle rejects more
actions/forks. Recalculation/replay is pure, not additive payouts. A future mutable
bankroll requires one selected authoritative branch and once-only application record
for HandId; no persistent application service is implemented.

## Event, observation and error isolation

Typed payloads cover Initialized, Posted, HoleDealt, Accepted, Returned, Closed,
Burned, BoardDealt, Runout, Ended, Exposed, Paid and Forked. Full accepted ordering
is deterministic. Public histories omit holes/burns; hidden event counts cause
revision gaps without carrying hidden values. PublicHandView contains selected
PublicGameState, public events/refunds/completeness, binding/stage and selected final
ledger. HandObservation adds only own cards and actor legal descriptors. Final table
stacks remain pre-settlement values; use the explicitly separate final ledger.

Privileged FullHand/ReplayRecord/EvaluationRecord/metadata are repr-redacted, but
asdict/full replay is still privileged. dump_public/dump_observation are supported
safe JSON paths, separate from dump_private_replay. No unrevealed opponent/future
board/burn/deck/seed/hidden-rank/omniscient references are projected. Hidden-equivalent
starts/folds and observer-independent views match under hidden card changes.
Showdown exposes only legitimate winners/prior exposures. Frozen dataclasses and
redaction do not constitute a Python security sandbox.

Policy-facing HandOutcome/ObservationOutcome/PublicOutcome/ReplayOutcome/SerializedOutcome
failures contain fixed HandError enums, never exception objects, arbitrary debug text,
tracebacks or evaluator context chains. Old privileged settlement can retain Python
exception context internally; this boundary catches it and returns selected values.
Atomic evaluation failure is regression-tested with chained private exception payloads.

## Replay and compatibility validation

Replay schema1 uses standard-library canonical JSON, explicit full initial deck,
config/HandId, caller-attested source/runtime/evaluator identity/config/dependency
metadata, bound accepted commands and complete event/evaluation evidence. Rebuild
system events from initial state and commands; recorded burns/cards/payouts are not
instructions. Actual replay invokes the compatible injected evaluator and compares
all generated evidence, including deterministic best-five representative, final
balances and reproducible selected observations. Return each stable initial/command
state, with logical automatic events included in its history.

Cached state audit reuses captured evaluator outputs for provenance/structure, not
independent semantic evaluation. Untrusted serialized records must use actual replay.
Unsupported identity is distinct from mismatch/evaluation failure. Complete replay
default rejects unfinished/truncated records; partial prefixes require explicit opt-in.
Tampered deck, action, private burn, event order/revisions, config, ranks, final ledger,
unknown fields/types, bool enum/card coercions, duplicate keys and malformed JSON reject.

Resource caps:1,024 commands,8,192 events,4MiB UTF-8 JSON,100,000 value nodes,
depth48, strings256, integer tokens19 digits, objects32 fields, two evaluation records.
Encoder and parser share limits; rejection never fabricates closure. No pickle,
input-controlled imports or executable content. These are resource/interchange caps,
not full legal-history coverage or absolute RSS/time guarantees. Source/seed metadata
are caller attestations; explicit deck is authoritative for durable replay. This is
not authentication against coherent replacement of the whole document. Portability
requires compatible schemas/rules/evaluator semantics, not merely a repeated seed.

## Independent fixtures and coverage

New tests/reference/full_hand.py imports no orchestration/betting helpers. Primitive
loops derive alternating hole assignment, burns/board/deck positions and exact wager
spending from action amount semantics (raise-to minus prior street amount). It checks
conservation at each financial event, independently matches returns to unmatched
street excess, and resets streets only on board deals. Existing independent best-of21
high_poker reference validates final hand ranks; existing unit-height settlement
reference validates payouts. PokerKit is not the sole correctness oracle.

Hand-derived fixtures cover both buttons, initial stacks/blinds/holes, fold on every
street, full checkdown, river showdown, actual kicker ties/wheel/royal-board ties,
all-ins at all four streets, immediate short-blind no-decision runouts, unequal
stacks/capped calls, early refunds retained through later streets, maximum supply,
wrong-hand/stale/branch/actor/illegal requests, immutable branches, source preservation,
atomic chained evaluator failure, settled rejection, partial/full replay, typed JSON
tampering/resource checks, selected public/player serialization and hidden equivalence.
Four bounded PokerKit agreement comparisons (checkdown+fold, both buttons) use the
old research harness only. All short-BB/multiple-odd-chip mismatch evidence remains.
No global RNG workaround or production simulator adapter was introduced.

[Raw complete-hand experiment](benchmarks/v0.3d-full-hand-validation.json),
`python -m scripts.validate_full_hand`:
- All starting stacks1..3, both buttons, deck seeds17/29: **36 configurations,
  220 nodes,184 accepted edges,228 injected rejections,144 completed hands**;
  **76 folds/68 showdowns**,144 full replay comparisons, max9 player actions.
  Explicit20,000-node cap. Enumerate all advertised integer priced actions and
  fold/check; finite exact tree covers these declared configs/decks only.
- Private seeds0..19, five hands each, starting stacks1..40, both buttons, explicit
  deck seeds sampled0..2^31-1: **100 completed hands,395 accepted actions,
  1,185 injected rejections,96 wrong-sibling rejections,292 replay comparisons**
  (100 complete+192 partial sibling prefixes). **36 folds/64 showdowns**; decisions
  by street171/76/74/74; max8 actions, explicit64-action path cap.
- Research schedules alternate passive, largest available wager, early fold and
  private-random descriptor/amount, not strategic optimization. Global RNG unchanged.
- Independent physical/cashflow evidence is checked at each stable state and for
  every hole/burn/board/action/refund event; existing constructors check intermediate
  card/accounting invariants. Public observation equality is compared on replay.
- Normal CI exercises a smaller stack1..2/seed17 tree and four random hands, alongside
  all hand-derived fixtures. Full raw evidence is larger, but still bounded.

This is not exhaustive NLHE, all decks, unrestricted stacks, multiway betting or a
complete independent legal-history oracle. Reuse previous independent betting/rule
fixtures and exact mathematical validation rather than claiming a second full engine.

## Executed checks

Local Apple M4 Max36GiB, macOS15.7.3 arm64, CPython3.12.16, PokerKit0.7.8,
pytest8.4.2/mypy1.18.2: **720 normal tests passed,1 slow deselected in11.76s**;
**one exhaustive test passed,720 deselected in24.34s**. All619 previous normal tests
remain, plus101 new full-hand cases. Exhaustive2,598,960 five-card hands/category/full
keys and7,462 complete ordered comparison values retained unchanged.
Strict mypy passes**28 production modules/16 scripts**. Dependency consistency passes.
Core-only and optional-PokerKit isolated installed-wheel modes pass at unchanged0.3.0a3:
complete fold/replay and selected public serialization in core-only mode; actual
8-action checkdown/40-card remainder/replay in optional mode. CI uses both modes on
3.11/3.12/3.13; final-head branch/PR links and actual logs belong to the PR follow-up,
not a claim that earlier green jobs certify a newer revision.

Two durable **synthetic** replay fixtures (fold/checkdown) record the actual explicit
decks and CPython3.12.16 provenance. They contain only artificial public test inputs,
not user/private hand data. Supported-runtime CI loads these same records, invokes
the compatible actual evaluator and verifies canonical reserialization. MANIFEST.in
now includes tests/*.json so source archives retain these fixtures; an actual sdist
inspection verifies both files, new modules and replay documentation are present.
No runtime dependency or package-version change is involved.

## Measured workload performance

[Raw benchmarks](benchmarks/v0.3d-macos-python312.json), source7ee0444 plus
per-file SHA256; implementation/harness hashes match final reviewed source. Apple
M4 Max36GiB, macOS15.7.3 arm64, CPython3.12.16; evaluator PP-PokerKitEvaluator1 /
PokerKit0.7.8. Default stacks200 each, blinds1/2, button0; micro deck seed17.

Five timed batches:30 operations each for ordinary jobs,3 each for long-history
jobs. Ordinary10 warmups and10 separate tracemalloc operations; long history3/3.
Median batch means and reciprocal operations/s. Prepared deck/root/evidence/JSON
excluded except named initialization; all normal API validation/audits and output
construction included. Checkdown includes legal actor-observation queries plus8
actual-evaluation action calls; prescribed bet/call sequence directly supplies8
actions and excludes observation queries. All-in paths include actual evaluation.
Replay invokes actual evaluation; serialization uses cached-evidence reachability
audit without reevaluation. One process/default GC, discarded outputs; no cold-start,
percentiles/concurrency or strategic decision pipeline.

| Workload | Median µs/op | ops/s | Separate traced peak bytes |
| --- | ---: | ---: | ---: |
| `initialize_explicit_deck` | 106.857 | 9,358.31 | 6,752 |
| `legal_via_actor_observation` | 166.006 | 6,023.90 | 6,872 |
| `ordinary_call` | 255.333 | 3,916.45 | 7,121 |
| `automatic_flop_after_bb_check` | 482.318 | 2,073.32 | 8,474 |
| `immediate_fold_settlement` | 422.971 | 2,364.23 | 8,842 |
| `complete_checkdown_actual_prepared_root` | 14,342.294 | 69.72 | 25,858 |
| `preflop_allin_full_runout_actual_prepared_root` | 1,327.771 | 753.14 | 13,647 |
| `call_after_prepared_allin_actual` | 1,057.987 | 945.19 | 12,126 |
| `complete_bet_call_sequence_actual_prepared_root` | 7,933.964 | 126.04 | 20,937 |
| `public_projection` | 163.243 | 6,125.83 | 6,872 |
| `full_replay_from_typed_evidence_actual` | 8,257.924 | 121.10 | 26,873 |
| `private_replay_serialization_includes_audit` | 2,197.381 | 455.09 | 122,372 |
| `private_json_parse_and_full_replay_actual` | 8,995.233 | 111.17 | 184,968 |
| `immutable_fork_includes_audit` | 156.451 | 6,391.76 | 7,065 |
| `branch_raise_history_2` | 642.444 | 1,556.56 | 9,226 |
| `audit_full_history_2` | 429.000 | 2,331.00 | 8,961 |
| `branch_raise_history_10` | 3,204.542 | 312.06 | 12,090 |
| `audit_full_history_10` | 2,753.528 | 363.17 | 11,825 |
| `branch_raise_history_30` | 17,355.042 | 57.62 | 18,274 |
| `audit_full_history_30` | 16,251.875 | 61.53 | 18,009 |
| `branch_raise_history_60` | 58,663.042 | 17.05 | 25,882 |
| `audit_full_history_60` | 57,234.778 | 17.47 | 25,617 |
| `branch_raise_history_90` | 127,229.889 | 7.86 | 35,849 |
| `audit_full_history_90` | 120,720.764 | 8.28 | 35,584 |

Bounded sustained workload:10 warmup hands, then **three300-hand batches** with
fresh caller-owned identities,32 prepared explicit decks(seed0..31), initialization,
identity/metadata construction, actor observation/legal selection,8 actions and
actual evaluation/settlement. No JSON/full replay/training. Batch seconds:
4.461565/4.339549/4.413211; median **67.9777 complete hands/s**. Every final supply400.
These are900 fixed-schedule research hands, not strategic performance or an inference
latency/large-tree/concurrent/sustained training claim.

Retaining100 forks: history0 parent **62,514 incremental /68,594 peak bytes**;
history90 parent **332,586 /360,490 bytes**. Parent storage excluded; betting state
and initial deck shared. Traced Python allocations are **not RSS**, unrestricted tree
memory or training resource guarantees. Checkdown JSON size is16,267 bytes on this
recorded workload; authoritative exact value remains in raw artifact.

New long-history audit is a substantial limitation: history90 branch **127.230ms**,
audit alone120.721ms, vs history10 branch3.205ms. Reconstructing prior actions invokes
existing per-street replay, yielding worst-case quadratic per call and potentially
cubic repeated action paths. Do not interpret these results as optimized CFR-ready
simulation. Historical~95% evaluator profiling bottleneck and O(history) betting audit
remain preserved in [future candidates](future-optimizations.md). No optimization was
implemented; full strategic decision latency and training readiness remain unknown.

## Critical review and corrected defects

Targeted local review examined request identity/public hashes, per-street revision
mapping, deal/card consumption, short-blind obligations, cumulative gross/net/refunds,
terminal result separation, event privacy, exception sanitization and replay semantics.
Independent references are separate mathematical checks, not external certification.

Confirmed defect: initial encoder lacked the decoder's node budget, allowing output
that its own reader could reject. Fix11329af enforces matching node/depth/string limits
and selected budget errors; six regression cases. Review also rejected bool-to-IntEnum
coercion in the whitelist codec and verified separate observer-independent public
views. A deep malformed-root test initially demanded a budget code despite being
rejected earlier as the wrong JSON root shape; its resource-specific fixture now uses
a valid envelope with an overdeep record. This corrected test classification, not a
suppressed validation failure. All final checks pass.

No older production correction, changed poker rule, concrete simulator dependency,
private upstream mutation, new mandatory library or unrequested optimization.

## Remaining limitations and gates

Exactly heads-up execution, finite command/event/JSON budgets, caller-enforced unique
identity allocation/metadata attestation, compatible deterministic evaluation required.
Cached state audits are not independent semantic reevaluation or cryptographic
provenance. Replay/state/JSON materialization and repeated history audits have meaningful
memory/time growth. No external mutable bankroll/once-only application service; no
multiway betting, tournament/rake/multiple boards, trained policy, strategy, CFR,
learning, neural model, screen capture, website/API or paid service. Dataclass privacy
is a supported-interface boundary, not a hostile-code sandbox.

Source/module/report/artifact preservation and all eight historical tags remain
required. V0.3E must independently assess information sets, replay/compatibility,
resource budgets, large trees/concurrency and necessary performance work. It is not
authorized here. Project license undecided; existing nonblocking Node.js Actions
warnings remain. No merge/version bump/tag/prerelease until final owner approval.
Total paid-service expenditure:**$0**.


## Change inventory

- `AGENTS.md`
- `CHANGELOG.md`
- `MANIFEST.in`
- `README.md`
- `docs/architecture.md`
- `docs/benchmarks/v0.3d-full-hand-validation.json`
- `docs/benchmarks/v0.3d-macos-python312.json`
- `docs/decisions/0007-full-hand-replay.md`
- `docs/future-optimizations.md`
- `docs/game-rules-v1.md`
- `docs/lifecycle-v1.md`
- `docs/replay-format-v1.md`
- `docs/roadmap.md`
- `docs/validation-v0.3d.md`
- `scripts/benchmark_full_hand.py`
- `scripts/hand_workloads.py`
- `scripts/smoke_distribution.py`
- `scripts/validate_full_hand.py`
- `src/poker_pro_ai/core/hand_engine.py`
- `src/poker_pro_ai/core/hand_replay.py`
- `src/poker_pro_ai/core/hand_types.py`
- `tests/fixtures/full_hand_v1_checkdown.json`
- `tests/fixtures/full_hand_v1_fold.json`
- `tests/reference/full_hand.py`
- `tests/test_architecture.py`
- `tests/test_full_hand.py`
