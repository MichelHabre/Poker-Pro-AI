"""Version-1 action descriptions, not betting legality or transitions."""

from dataclasses import dataclass
from enum import Enum

from poker_pro_ai.core.game_config import PlayerId, integer


class BettingRound(Enum):
    PREFLOP = "preflop"
    FLOP = "flop"
    TURN = "turn"
    RIVER = "river"


class ActionKind(Enum):
    FOLD = "fold"
    CHECK = "check"
    CALL = "call"
    BET = "bet"
    RAISE = "raise"


class AmountKind(Enum):
    NONE = "none"
    ADDITIONAL = "additional"
    STREET_TOTAL_TO = "street-total-to"


def amount_kind(kind: ActionKind) -> AmountKind:
    """Raise amount is total street commitment; call/bet amount is additional."""
    if not isinstance(kind, ActionKind):
        raise ValueError("Expected ActionKind")
    if kind is ActionKind.RAISE:
        return AmountKind.STREET_TOTAL_TO
    if kind in (ActionKind.CALL, ActionKind.BET):
        return AmountKind.ADDITIONAL
    return AmountKind.NONE


@dataclass(frozen=True, slots=True)
class Action:
    """No separate ALL_IN action: exhausting a stack is a transition outcome."""

    kind: ActionKind
    amount: int | None = None

    def __post_init__(self) -> None:
        convention = amount_kind(self.kind)
        if convention is AmountKind.NONE:
            if self.amount is not None:
                raise ValueError("Fold/check cannot carry an amount")
        else:
            if self.amount is None:
                raise ValueError("Call/bet/raise require an explicit positive amount")
            integer(self.amount, "action amount", 1)

    @property
    def amount_kind(self) -> AmountKind:
        return amount_kind(self.kind)


@dataclass(frozen=True, slots=True)
class ActionRequest:
    """Future compare-and-apply request; revision guards stale observations."""

    player: PlayerId
    action: Action
    expected_revision: int

    def __post_init__(self) -> None:
        if not isinstance(self.player, PlayerId) or not isinstance(self.action, Action):
            raise ValueError("Expected player identity and Action")
        integer(self.expected_revision, "expected_revision")


@dataclass(frozen=True, slots=True)
class LegalAction:
    """Future generator output; bounds use Action.amount_kind, inclusive.

    A short all-in may have min=max below a full raise threshold. This record
    neither derives that threshold nor proves legality in any game state.
    """

    kind: ActionKind
    minimum: int | None = None
    maximum: int | None = None

    def __post_init__(self) -> None:
        if amount_kind(self.kind) is AmountKind.NONE:
            if self.minimum is not None or self.maximum is not None:
                raise ValueError("Unpriced actions cannot have amount bounds")
        else:
            if self.minimum is None or self.maximum is None:
                raise ValueError("Priced actions need both bounds")
            integer(self.minimum, "minimum", 1)
            integer(self.maximum, "maximum", 1)
            if self.minimum > self.maximum:
                raise ValueError("Reversed action bounds")
            if self.kind is ActionKind.CALL and self.minimum != self.maximum:
                raise ValueError("Call has one exact additional contribution")


@dataclass(frozen=True, slots=True)
class ActionEvent:
    """Public completed action; actual contribution is distinct from raise-to.

    Only betting actions appear here, not card deals, seeds or debug messages.
    Replaying these events alone is not sufficient to reconstruct a hand.
    """

    sequence: int
    player: PlayerId
    round: BettingRound
    action: Action
    contributed: int
    all_in: bool = False

    def __post_init__(self) -> None:
        integer(self.sequence, "sequence")
        integer(self.contributed, "contributed")
        if not isinstance(self.player, PlayerId) or not isinstance(self.round, BettingRound):
            raise ValueError("Expected typed identity/round")
        if not isinstance(self.action, Action) or type(self.all_in) is not bool:
            raise ValueError("Expected Action and bool all_in")
        if self.action.kind in (ActionKind.FOLD, ActionKind.CHECK):
            if self.contributed or self.all_in:
                raise ValueError("Fold/check cannot contribute or become all-in")
        elif self.action.kind in (ActionKind.CALL, ActionKind.BET):
            if self.contributed != self.action.amount:
                raise ValueError("Call/bet event must match its additional amount")
        elif not self.contributed or self.action.amount is None or self.contributed > self.action.amount:
            raise ValueError("Raise contribution must be positive and at most raise-to")


class ActionErrorCode(Enum):
    STALE_REVISION = "stale-revision"
    WRONG_ACTOR = "wrong-actor"
    ILLEGAL_ACTION = "illegal-action"
    INVALID_AMOUNT = "invalid-amount"


@dataclass(frozen=True, slots=True)
class ActionValidationError:
    """Typed future rejection; fixed codes avoid arbitrary hidden debug payloads."""

    code: ActionErrorCode

    def __post_init__(self) -> None:
        if not isinstance(self.code, ActionErrorCode):
            raise ValueError("Expected ActionErrorCode")
