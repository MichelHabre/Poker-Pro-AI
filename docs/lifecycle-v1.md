# Full-hand lifecycle and event history — schema 1

Approved V0.3D specification for v0.3.0-alpha.4. Implements nlhe-cash-v1 heads-up cash only,
zero rake, single board/deck, integer chips and existing <=2^63-1 supply. General
2–9-player settlement remains independently available; this is not multiway betting.
See [ADR 0007](decisions/0007-full-hand-replay.md). No older schema is replaced.

## Composition and ownership

HandEngine composes unchanged GameConfig/SimulatorState schema1, BettingState
schema2 and settlement schema1. FullHand schema1 carries caller HandId, explicit
initial deck/config, replay metadata, accepted bound commands, full typed events,
current betting state, cumulative refunds and separate final settlement. Immutable
input values are shared where possible. Local per-call builders never mutate the
source; output publishes only after all automatic transitions succeed.

Direct dataclass construction proves structure, not historical reachability. Engine
operations audit from the explicit initial inputs and accepted commands. Audit uses
stored evaluator outputs only to verify a previously captured immutable history;
it does not independently prove semantic hand ranks. Untrusted replay import must
use actual replay with the compatible injected evaluator. No Python object contract
is a security sandbox, authenticity mechanism or untrusted-code isolation boundary.

## Logical stages and stable boundaries

| Logical stage | Typed evidence | Externally returned state |
| --- | --- | --- |
| Initialization | Initialized, Posted, HoleDealt, optional Returned | Continue automatically |
| Await player action | Stable FullHand with HandStage.ACTION and selected legal bounds | Yes |
| Accepted action | Accepted(ActionEvent) and any Returned | Continue automatically |
| Completed street | Closed(BettingRound) | Continue automatically |
| Automatic progression | Burned, BoardDealt | Next decision or continue runout |
| All-in runout | Runout for each closed street needing more board | Continue without fabricated checks |
| Terminal awaiting settlement | Ended(TerminalReason) | Continue atomically to settlement |
| Showdown exposure | Exposed required winning/prior exposed hands | Included in final evidence |
| Successfully settled | Paid(selected ledger), HandStage.SETTLED | Yes; no more actions/forks |
| Rejection/orchestration failure | Fixed HandError in outcome, no accepted event | Original source unchanged |

Intermediate stages are explicit events, not writable half-dealt snapshots. This
preserves existing physical-card invariants. A failed terminal evaluation rejects
the entire triggering call, including its tentative action/system events; retry
from the unchanged source with a working compatible evaluator. External evaluator
side effects are outside the immutable state contract.

## Dealing and streets

Use explicit52-card tuple; first card is next. HU left of button receives first
hole card; alternate twice. Post min(stack,blind) and retain gross postings plus
normalization refund evidence. After a closed nonterminal street, burn one then
flop3/turn1/river1. Reset street contributions only, preserve net totals/private
hands/public action history. Increment the lower physical snapshot revision for
street progression and use existing open_round on this internally derived origin.
Normal execution never accepts caller-prepared postflop origins. The lower-level
trusted interface remains unchanged for separate research fixtures.

Existing betting response metadata decides whether another meaningful action exists.
When at most one funded live player has no real outstanding response, close/runout
without fake checks, raises or self-bets. A real capped call/fold response remains.
Fold stops all later dealing. Complete showdown uses4 holes+3 burns+5 board and40
undealt cards; every new physical snapshot validates the52-card partition.

## Identity, branch binding and revisions

HandId(namespace,value) is explicitly allocated by the caller. Distinct independent
hands need distinct values within the caller's experiment/session namespace, even
if config/deck coincide. There is no hidden global counter or allocation registry.
Hand identity persists across hypothetical branches; do not derive it from cards,
seed or deck hashes. Allocate distinct BranchId labels for distinct explicit sibling
forks. Identical parent/label/path denotes the same hypothetical branch identity.

HandRequest includes StateBinding(hand,revision,path), player and Action. Path is
SHA256 of public initial config/HandId and accepted action/fork choices, never hidden
cards or metadata. Full revision is accepted lifecycle event count. Different choices
or fork labels distinguish siblings at the same revision. Same visible history with
different legitimately hidden information produces the same public binding. Hashes
bind state paths; they do not authenticate a caller or cure duplicate HandId allocation.

Betting revision remains the lower schema's origin+action count with one increment
per new street. ActionEvent.sequence counts only player betting actions. ChipReturn
retains its original round/player/amount/betting revision; HandEvent.revision supplies
its unique full-hand event position. Hidden deal/burn events cause revision gaps in
public histories; their counts do not encode card values. All authoritative events
are sequentially numbered. Rejections append nothing and advance no revision.

## Refund and final accounting

Collect each newly added current-street return suffix exactly once, including initial
blind normalization; retain all preceding street returns on the full envelope.
For each player, gross=actual blind posting+sum(ActionEvent.contributed). Before
settlement verify gross=net committed+all earlier returns and remaining+net=starting.
Then build Participant with cumulative recorded_returns and call existing settle
with refund_provenance_complete=True. No flag-only upgrade of imported provenance.
Active public views mark the entire accepted prefix complete; final views mark the
full hand complete. Lower imported snapshot settlement remains explicitly incomplete.

Final balances=remaining+new settlement refunds+pot awards; hand profit=final-starting.
Exact sum(final)=starting supply and sum(profit)=0. Old returned chips are already in
remaining stacks; do not credit them again. Pre-settlement table balances/escrow remain
intact even in a settled FullHand; final balances live only in the separate ledger.
Repeated calculation/replay yields absolute balances, not additive payouts. Future
mutable bankroll application must choose one authoritative branch and maintain a
once-only application record for the unique HandId; no such service exists here.

## Public and privileged boundaries

Privileged FullHand, ReplayRecord, HoleDealt, Burned, EvaluationRecord and metadata
retain complete replay information. Their debug representations redact hidden data;
generic asdict/full serialization is still privileged and is never a policy view.
HandEngine.public returns PublicHandView: selected PublicGameState, public events,
refunds/completeness, lifecycle/binding and optional public final ledger. observe adds
only the observer's own hand and actor-only legal descriptors. Fold exposes no cards;
showdown exposes winners and legitimately prior exposures under existing rules.

Only initialized/config, posted blinds, actions, returns, closed streets, public board,
runout, terminal reason, legitimate exposures, selected payouts and caller fork labels
are public events. No other holes, burns, future deck, seed, hidden rank evidence or
replay metadata is projected. dump_public/dump_observation are supported safe JSON
paths; dump_private_replay is privileged. Policy-facing outcomes contain fixed enum
errors, never arbitrary messages, raw exceptions, traceback/context or evaluator chains.
The old privileged settlement exception context remains internal; it is not returned.

## Resource and readiness limits

At most1,024 accepted action/fork commands and8,192 lifecycle events per hand.
Budget exhaustion is a rejection, not a fake terminal hand. Valid unlimited NLHE
histories can exceed this interchange/research budget. Cached-evidence provenance
audits rebuild history; existing per-street validation makes worst-case full audits
quadratic per call and cumulative repeated action paths potentially cubic. Tuple
history copies also grow. These correctness-first costs and actual memory/time data
are [V0.3E candidates](future-optimizations.md), not training readiness or promised
speedups. V0.3E and V0.4 require separate approval.
