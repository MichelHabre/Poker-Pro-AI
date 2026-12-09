# Exact heads-up decision information — version 1

Approved DecisionInformation version1 specification for V0.3E / v0.3.0-alpha.5.
Research preparation only; no policy/CFR/training or completed game-theoretic framework.
The constructor accepts an already selected HandObservation, never a privileged
FullHand or replay. An observation is a value contract, not authenticated provenance;
use an engine-produced selected observation at an actual acting-player boundary.
Reject terminal/nonacting inputs. This does not validate an imported observation's
entire legal reachability; the originating engine owns that responsibility.

## Canonical fields

Use clockwise seat indices rather than operational PlayerId strings. Include schema
and rules version, chip unit, initial stacks by seat, button, blinds, acting/observing
seat, own two actually observed cards, current public board, current street, public
player stack/street/total/fold/revealed status, full ordered public betting sequence
(seat, street, kind, amount, actual contributed chips, original all-in flag), and
exact current legal descriptors. Card codes retain all ranks/suits without bucketing,
suit isomorphism or hand abstraction. Retain own-card order as observed, conservatively.
No opponent unrevealed cards, deck, burns, private RNG or seed. No operational HandId,
namespace, BranchId, revisions, binding digest, source/runtime/evaluator metadata.
Public fork labels are operational traversal history, not poker observations/actions.

## Perfect recall argument and limits

The exact chronological betting sequence retains every past action, including own
choices and the street on which each occurred. Initial positions/stacks/blinds/rules
and action spending reconstruct prior public financial states and decision contexts;
current board supplies each earlier public board as its 0/3/4/5-card prefix. Fixed own
hole cards retain prior private observations. Under this heads-up, single-board,
no-new-private-information, deterministic selected-rule representation, equal keys
therefore have equal remembered legitimate decision observations and own action
sequences. Different betting histories are never merged just because current stacks,
pot and board match. A different game, observation timing, optional exposures,
multiple boards or imperfect-recall abstraction requires a separate version/spec.
This argument does not establish equilibrium, solving feasibility or full-game
training readiness. No claim that a generic arbitrary external key is trustworthy.

Independent hands with identical legitimate observations but different operational
IDs/source/seeds/fork labels yield equal keys. Hidden-card/deck changes preserving
own/public cards yield equal keys. Tests must distinguish different observed cards,
board/action/order/position/blind/stack context and preserve remembered histories.
Exact key equality is separate from future abstraction and from request authentication.


## Approval and limits

Owner final technical approval preserves own-card/public-board information, initial
position/blind/stack context, current public finances, exact legal descriptors and
complete remembered public betting sequence. Operational identities and hidden data
remain excluded. The conditional perfect-recall argument above depends on the stated
single-board/current-rules/observation assumptions; it is not a machine-checked full-
game proof. No strategy abstraction, CFR or training is approved. Historical validation
and durable replay fixtures remain preserved. See [release notes](release-notes-v0.3e.md).
