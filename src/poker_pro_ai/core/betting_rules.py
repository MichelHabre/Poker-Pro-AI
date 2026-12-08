"""Integer betting-right formulas and a private per-street reducer, rules v1.

Only the scalar formulas describe multiway fixtures. The reducer is a heads-up
implementation detail, not a public multiway simulator or payout engine.
"""

from dataclasses import dataclass, replace

from poker_pro_ai.core.game_actions import Action, ActionKind, BettingRound, LegalAction
from poker_pro_ai.core.game_config import integer
from poker_pro_ai.core.game_state import PlayerState


def wager_level(actual_highest: int, nominal: int, funded_players: int) -> int:
    """Nominal preflop bring-in applies when at least two players can contest it."""
    integer(actual_highest, "actual_highest")
    integer(nominal, "nominal")
    if type(funded_players) is not int or not 0 <= funded_players <= 9:
        raise ValueError("Expected funded-player count in [0,9]")
    return max(actual_highest, nominal if funded_players >= 2 else 0)


def can_reopen(last_wager: int | None, highest: int, full_increment: int) -> bool:
    """None denotes unacted/checked; a prior wager needs a cumulative full raise."""
    integer(highest, "highest")
    integer(full_increment, "full_increment", 1)
    if last_wager is None:
        return True
    integer(last_wager, "last_wager")
    return highest - last_wager >= full_increment


def full_raise_to(highest: int, full_increment: int) -> int:
    """May exceed chip budget: then only a smaller stack-exhausting raise exists."""
    integer(highest, "highest")
    integer(full_increment, "full_increment", 1)
    return highest + full_increment


@dataclass(frozen=True, slots=True)
class WagerMark:
    """Public per-player last action and historical street commitment at that action."""

    kind: ActionKind | None = None
    street_to: int = 0

    def __post_init__(self) -> None:
        integer(self.street_to, "street_to")
        if self.kind is not None and not isinstance(self.kind, ActionKind):
            raise ValueError("Expected last action kind")
        if self.kind is None and self.street_to:
            raise ValueError("Unacted player cannot have a wager mark")


@dataclass(frozen=True, slots=True)
class RoundInfo:
    """Schema-2 public metadata; indices follow configured clockwise seats.

    Pending is a response queue, not inferred from contribution equality. The
    actor is its first element; completion is derived from an empty queue.
    """

    marks: tuple[WagerMark, ...]
    pending: tuple[int, ...]
    last_full_increment: int

    def __post_init__(self) -> None:
        integer(self.last_full_increment, "last_full_increment", 1)
        if type(self.marks) is not tuple or len(self.marks) != 2 or any(not isinstance(m, WagerMark) for m in self.marks):
            raise ValueError("Heads-up round requires two immutable wager marks")
        if type(self.pending) is not tuple or any(type(i) is not int or i not in (0, 1) for i in self.pending):
            raise ValueError("Expected immutable heads-up response indices")
        if len(set(self.pending)) != len(self.pending):
            raise ValueError("Duplicate response obligation")

    @property
    def complete(self) -> bool:
        return not self.pending


@dataclass(frozen=True, slots=True)
class _Cursor:
    players: tuple[PlayerState, ...]
    info: RoundInfo
    nominal: int

    @property
    def highest(self) -> int:
        return wager_level(max(p.street_contribution for p in self.players), self.nominal,
                           sum(not p.folded and p.stack > 0 for p in self.players))


def _trim(players: tuple[PlayerState, ...], pending: tuple[int, ...]) -> tuple[int, ...]:
    live = [i for i, p in enumerate(players) if not p.folded]
    funded = [i for i in live if players[i].stack]
    if len(live) < 2:
        return ()
    if len(funded) == 1:
        i = funded[0]
        # A real outstanding call remains; no artificial check/bet against all-in.
        return (i,) if players[i].street_contribution < max(players[j].street_contribution for j in live) else ()
    return tuple(i for i in pending if i in funded)


def _seed(players: tuple[PlayerState, ...], round_: BettingRound, big_blind: int, button: int) -> _Cursor:
    first = button if round_ is BettingRound.PREFLOP else 1-button
    queue = _trim(players, (first, 1-first))
    return _Cursor(players, RoundInfo((WagerMark(), WagerMark()), queue, big_blind),
                   big_blind if round_ is BettingRound.PREFLOP else 0)


def _legal(cursor: _Cursor) -> tuple[LegalAction, ...]:
    if cursor.info.complete:
        return ()
    i = cursor.info.pending[0]
    p = cursor.players[i]
    owed = max(0, cursor.highest - p.street_contribution)
    result = [LegalAction(ActionKind.FOLD)]  # rules v1 permits voluntary free folds.
    if owed:
        call = min(owed, p.stack)
        result.append(LegalAction(ActionKind.CALL, call, call))
    else:
        result.append(LegalAction(ActionKind.CHECK))
    mark = cursor.info.marks[i]
    prior = None if mark.kind in (None, ActionKind.CHECK) else mark.street_to
    opponent = cursor.players[1-i]
    maximum = p.stack + p.street_contribution
    if (not opponent.folded and opponent.stack and maximum > cursor.highest
            and can_reopen(prior, cursor.highest, cursor.info.last_full_increment)):
        minimum = min(maximum, full_raise_to(cursor.highest, cursor.info.last_full_increment))
        kind = ActionKind.BET if cursor.highest == 0 else ActionKind.RAISE
        result.append(LegalAction(kind, minimum, maximum))
    return tuple(result)


def _accepts(descriptor: LegalAction, action: Action) -> bool:
    if descriptor.kind is not action.kind:
        return False
    if descriptor.minimum is None:
        return action.amount is None
    return (action.amount is not None and descriptor.maximum is not None
            and descriptor.minimum <= action.amount <= descriptor.maximum)


def _normalize(cursor: _Cursor) -> tuple[_Cursor, tuple[tuple[int, int], ...]]:
    if not cursor.info.complete:
        return cursor, ()
    a, b = cursor.players
    high = 0 if a.street_contribution > b.street_contribution else 1
    amount = abs(a.street_contribution - b.street_contribution)
    if not amount:
        return cursor, ()
    players = list(cursor.players)
    p = players[high]
    players[high] = replace(p, stack=p.stack+amount,
                            street_contribution=p.street_contribution-amount,
                            total_contribution=p.total_contribution-amount)
    return replace(cursor, players=tuple(players)), ((high, amount),)


def _step(cursor: _Cursor, action: Action) -> tuple[_Cursor, int, bool, tuple[tuple[int, int], ...]]:
    """Pure accepted-action reducer; no mutation, cards, RNG, history or payouts."""
    if not any(_accepts(d, action) for d in _legal(cursor)):
        raise ValueError("Action is outside legal descriptors")
    i = cursor.info.pending[0]
    p = cursor.players[i]
    spent = 0
    if action.kind in (ActionKind.CALL, ActionKind.BET):
        assert action.amount is not None
        spent = action.amount
    elif action.kind is ActionKind.RAISE:
        assert action.amount is not None
        spent = action.amount - p.street_contribution
    updated = replace(p, stack=p.stack-spent, street_contribution=p.street_contribution+spent,
                      total_contribution=p.total_contribution+spent,
                      folded=action.kind is ActionKind.FOLD)
    players = list(cursor.players)
    players[i] = updated
    marks = list(cursor.info.marks)
    marks[i] = WagerMark(action.kind, updated.street_contribution)
    increment = cursor.info.last_full_increment
    if action.kind in (ActionKind.BET, ActionKind.RAISE):
        increase = updated.street_contribution-cursor.highest
        if increase >= increment:
            increment = increase
        pending: tuple[int, ...] = (1-i,)
    else:
        pending = cursor.info.pending[1:]
    info = RoundInfo(tuple(marks), _trim(tuple(players), pending), increment)
    new, returns = _normalize(_Cursor(tuple(players), info, cursor.nominal))
    return new, spent, updated.all_in, returns
