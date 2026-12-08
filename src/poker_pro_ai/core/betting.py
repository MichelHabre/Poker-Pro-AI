"""Executable heads-up betting only: no settlement, automatic dealing or strategy."""

from dataclasses import replace

from poker_pro_ai.core.betting_rules import _Cursor, _accepts, _legal, _normalize, _seed, _step
from poker_pro_ai.core.betting_state import (
    BettingError, BettingObservation, BettingResult, BettingState, _context, _returns, _table,
)
from poker_pro_ai.core.cards import Card, validate_cards
from poker_pro_ai.core.game_actions import ActionEvent, ActionRequest, LegalAction
from poker_pro_ai.core.game_config import GameConfig, MAX_CHIPS, PlayerId
from poker_pro_ai.core.game_state import Phase, PlayerState, PrivatePlayerState, SimulatorState, TableState, observe


def open_round(snapshot: SimulatorState) -> BettingState:
    """Open a street from a caller-prepared validated physical snapshot.

    Preflop requires exact initial postings. Postflop requires zero street bets,
    equal prior net commitments, two live players, no actor/current-round actions.
    This trusted import boundary does NOT validate prior deal/hand reachability.
    No automatic street advance or deck consumption occurs here.
    """
    if not isinstance(snapshot, SimulatorState):
        raise ValueError("Expected SimulatorState")
    snapshot.validate()
    origin = snapshot.table
    round_ = _context(origin)
    cursor, entries = _normalize(_seed(origin.players, round_, origin.config.big_blind,
                                       origin.config.button.value))
    table = _table(origin, cursor, origin.history, origin.revision)
    return BettingState(replace(snapshot, table=table), origin, cursor.info,
                        _returns(cursor, entries, round_, origin.revision))


def initialize(config: GameConfig, deck_order: tuple[Card, ...]) -> BettingState:
    """Post blinds and deal two rounds clockwise from left of the HU button.

    Caller supplies the complete immutable deck, e.g. Deck(seed=...).remaining.
    No shuffle, RNG, evaluator, burn, board or external library is invoked.
    """
    if not isinstance(config, GameConfig) or len(config.seats) != 2:
        raise ValueError("Executable betting initialization supports heads-up only")
    if type(deck_order) is not tuple or len(validate_cards(deck_order)) != 52:
        raise ValueError("Initialization requires a full immutable 52-card deck")
    players = []
    for i, seat in enumerate(config.seats):
        nominal = config.small_blind if i == config.button.value else config.big_blind
        posted = min(nominal, seat.starting_stack)
        players.append(PlayerState(seat.player, seat.seat, seat.starting_stack-posted, posted, posted))
    first = 1-config.button.value
    private = []
    for i, seat in enumerate(config.seats):
        offset = 0 if i == first else 1
        private.append(PrivatePlayerState(seat.player, (deck_order[offset], deck_order[offset+2])))
    table = TableState(config, tuple(players), Phase.PREFLOP)
    return open_round(SimulatorState(table, tuple(private), deck_order[4:]))


def legal_actions(state: BettingState) -> tuple[LegalAction, ...]:
    """Inclusive exact bounds; application uses this same descriptor predicate."""
    if not isinstance(state, BettingState):
        raise ValueError("Expected schema-2 heads-up BettingState")
    state.validate()
    if state.snapshot.table.revision == MAX_CHIPS:
        return ()
    return _legal(_Cursor(state.snapshot.table.players, state.info, state.nominal_bring_in))


def apply_action(state: BettingState, request: ActionRequest) -> BettingResult:
    """Atomic pure transition. Rejections carry no state/debug/private payload."""
    if not isinstance(state, BettingState):
        return BettingResult(error=BettingError.UNSUPPORTED_STATE)
    state.validate()
    if not isinstance(request, ActionRequest):
        return BettingResult(error=BettingError.INVALID_REQUEST)
    table = state.snapshot.table
    if request.expected_revision != table.revision:
        return BettingResult(error=BettingError.STALE_REVISION)
    if state.info.complete:
        return BettingResult(error=BettingError.ROUND_COMPLETE)
    if request.player != table.actor:
        return BettingResult(error=BettingError.WRONG_ACTOR)
    if table.revision == MAX_CHIPS:
        return BettingResult(error=BettingError.REVISION_LIMIT)
    cursor = _Cursor(table.players, state.info, state.nominal_bring_in)
    descriptors = _legal(cursor)
    candidates = [d for d in descriptors if d.kind is request.action.kind]
    if not candidates:
        return BettingResult(error=BettingError.ILLEGAL_ACTION)
    if not any(_accepts(d, request.action) for d in candidates):
        return BettingResult(error=BettingError.INVALID_AMOUNT)
    cursor, spent, all_in, entries = _step(cursor, request.action)
    revision = table.revision+1
    event = ActionEvent(len(table.history), request.player, state.round, request.action, spent, all_in)
    new_table = _table(state.origin, cursor, table.history+(event,), revision)
    updated = BettingState(replace(state.snapshot, table=new_table), state.origin, cursor.info,
                           state.returns+_returns(cursor, entries, state.round, revision))
    return BettingResult(state=updated)


def observe_betting(state: BettingState, observer: PlayerId) -> BettingObservation:
    """Project existing safe observation plus only current public betting values."""
    if not isinstance(state, BettingState):
        raise ValueError("Expected BettingState")
    state.validate()
    if not isinstance(observer, PlayerId):
        raise ValueError("Expected PlayerId")
    view = observe(state.snapshot, observer)
    cursor = _Cursor(state.snapshot.table.players, state.info, state.nominal_bring_in)
    legal = _legal(cursor) if observer == state.snapshot.table.actor and state.snapshot.table.revision < MAX_CHIPS else ()
    return BettingObservation(view, state.info, state.returns, legal)
