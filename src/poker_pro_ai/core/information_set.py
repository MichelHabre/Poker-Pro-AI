"""Exact legitimate decision recall, independent of operational hand identity.

See docs/information-set-v1.md. No strategy, abstraction or authentication.
"""
from dataclasses import dataclass

from poker_pro_ai.core.cards import Card
from poker_pro_ai.core.game_actions import ActionKind, BettingRound, LegalAction
from poker_pro_ai.core.hand_types import HandObservation, HandStage


@dataclass(frozen=True, slots=True)
class RememberedAction:
    seat: int
    round: BettingRound
    kind: ActionKind
    amount: int | None
    contributed: int
    all_in: bool


@dataclass(frozen=True, slots=True)
class VisibleSeat:
    stack: int
    street_contribution: int
    total_contribution: int
    folded: bool
    revealed: bool


@dataclass(frozen=True, slots=True)
class DecisionInformation:
    """Hashable version-1 exact key, never a privileged state reference.

    Construct using decision_information from engine-selected observations. Public
    value construction does not certify reachability or create execution privileges.
    """
    acting_seat: int
    button: int
    starting_stacks: tuple[int,...]
    blinds: tuple[int,int]
    chip_unit: str
    rules: str
    own_cards: tuple[Card,...]
    board: tuple[Card,...]
    round: BettingRound
    seats: tuple[VisibleSeat,...]
    actions: tuple[RememberedAction,...]
    legal: tuple[LegalAction,...]
    schema_version: int = 1


def decision_information(view: HandObservation) -> DecisionInformation:
    """Reject nondecision/nonactor observations; retain full public action recall."""
    if not isinstance(view,HandObservation) or view.stage is not HandStage.ACTION:
        raise ValueError('Expected selected acting-player observation')
    table = view.player.public.table
    table.validate()
    if len(table.players) != 2 or table.actor != view.player.own.player or not view.legal:
        raise ValueError('Expected heads-up acting-player decision')
    seats = {p.player:i for i,p in enumerate(table.players)}
    return DecisionInformation(seats[view.player.own.player],table.config.button.value,
        tuple(s.starting_stack for s in table.config.seats),
        (table.config.small_blind,table.config.big_blind),table.config.chip_unit,
        table.config.rules_version,view.player.own.hole_cards,table.board,
        BettingRound(table.phase.value),
        tuple(VisibleSeat(p.stack,p.street_contribution,p.total_contribution,p.folded,p.revealed) for p in table.players),
        tuple(RememberedAction(seats[e.player],e.round,e.action.kind,e.action.amount,e.contributed,e.all_in) for e in table.history),
        view.legal)
