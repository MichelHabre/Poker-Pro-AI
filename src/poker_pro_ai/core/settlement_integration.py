"""Terminal-only heads-up settlement; no mutable payout application or orchestration."""

from dataclasses import dataclass, field

from poker_pro_ai.core.betting_state import BettingState, ChipReturn
from poker_pro_ai.core.evaluation import HandEvaluator
from poker_pro_ai.core.game_actions import BettingRound
from poker_pro_ai.core.game_state import Phase
from poker_pro_ai.core.settlement import SettlementResult, settle
from poker_pro_ai.core.settlement_types import Participant, SettlementError, SettlementFailure, records


@dataclass(frozen=True, slots=True)
class SettledBettingState:
    """Distinct final lifecycle type. Never accepted as BettingState for payouts.

    Previous refunds remain associated with original revisions; final balances are
    absolute. Prior imported streets do not imply complete refund provenance.
    """
    source: BettingState = field(repr=False)
    result: SettlementResult
    previous_returns: tuple[ChipReturn, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.source, BettingState) or not isinstance(self.result, SettlementResult):
            raise ValueError('Expected source betting state and final result')
        self.source.validate()
        self.result.validate()
        records(self.previous_returns, ChipReturn)
        table = self.source.snapshot.table
        if table.phase is not Phase.TERMINAL or not self.source.info.complete or table.terminal is None:
            raise ValueError('Expected terminal-awaiting-settlement source')
        if self.previous_returns != self.source.returns:
            raise ValueError('Refund provenance changed')
        if self.result.plan.participants != participants_from(self.source):
            raise ValueError('Settlement source accounting changed')
        if (self.result.reason != table.terminal.reason or self.result.button != table.config.button
                or self.result.board != table.board or self.result.chip_unit != table.config.chip_unit
                or self.result.refund_provenance_complete != (self.source.round is BettingRound.PREFLOP)):
            raise ValueError('Settlement context changed')
        hands = {h.player: h for h in self.source.snapshot.private}
        if any(h != hands[h.player] for h in self.result.exposed):
            raise ValueError('Exposed hands disagree with original cards')
        required = {p.player for p in table.players if p.revealed}
        if not required <= {h.player for h in self.result.exposed}:
            raise ValueError('Previously exposed hands lost')


def participants_from(state: BettingState) -> tuple[Participant, ...]:
    """Read net escrow; previous current-street returns are never added to escrow."""
    return tuple(Participant(p.player, p.seat, seat.starting_stack, p.stack,
        p.total_contribution, p.folded, sum(r.amount for r in state.returns if r.player == p.player))
        for p, seat in zip(state.snapshot.table.players, state.snapshot.table.config.seats))


def settle_betting(state: BettingState, evaluator: HandEvaluator | None = None) -> SettledBettingState:
    """Accept only schema-2 closed terminal input. Repeated calculation is pure."""
    if not isinstance(state, BettingState):
        raise SettlementFailure(SettlementError.NOT_TERMINAL)
    try:
        state.validate()
    except (ValueError, TypeError, AttributeError):
        raise SettlementFailure(SettlementError.INVALID_INPUT) from None
    table = state.snapshot.table
    if table.phase is not Phase.TERMINAL or table.terminal is None or not state.info.complete:
        raise SettlementFailure(SettlementError.NOT_TERMINAL)
    result = settle(participants_from(state), table.config.button, table.terminal.reason,
        table.board, state.snapshot.private, evaluator,
        tuple(p.player for p in table.players if p.revealed), state.round is BettingRound.PREFLOP, table.config.chip_unit)
    return SettledBettingState(state, result, state.returns)
