"""Exact Kuhn poker model (ADR0010); no strategy or solver.

Privileged states contain both cards. Only KuhnInformation is a selected view.
Player indices 0/1 correspond to human Player1/2. Net payoffs include the ante.
"""

from dataclasses import dataclass
from fractions import Fraction
from itertools import permutations

from poker_pro_ai.core.extensive_game import (
    ChanceNode, GameValidationError, Node, PlayerNode, TerminalNode,
)

RANKS = ('J', 'Q', 'K')
DEALS = tuple(''.join(pair) for pair in permutations(RANKS, 2))
# Public prefixes, actor and legal edges, in deterministic order.
_DECISIONS: dict[tuple[str, ...], tuple[int, tuple[str, ...]]] = {
    (): (0, ('check', 'bet')),
    ('check',): (1, ('check', 'bet')),
    ('bet',): (1, ('call', 'fold')),
    ('check', 'bet'): (0, ('call', 'fold')),
}
_TERMINALS = frozenset({('check', 'check'), ('bet', 'call'), ('bet', 'fold'),
                        ('check', 'bet', 'call'), ('check', 'bet', 'fold')})


@dataclass(frozen=True)
class KuhnState:
    """Immutable reachable privileged state; None deal denotes only the root."""

    deal: str | None = None
    public: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if (type(self.public) is not tuple
                or any(type(action) is not str for action in self.public)):
            raise GameValidationError('public actions must be tuple of strings')
        if self.deal is None:
            if self.public:
                raise GameValidationError('undealt root cannot contain actions')
        elif (type(self.deal) is not str or self.deal not in DEALS
              or self.public not in _DECISIONS and self.public not in _TERMINALS):
            raise GameValidationError('invalid deal or unreachable public history')


@dataclass(frozen=True)
class KuhnInformation:
    """Acting player, own card and ordered public actions only; no hidden fields."""

    player: int
    rank: str
    public: tuple[str, ...]

    def __post_init__(self) -> None:
        if (type(self.player) is not int or self.player not in (0, 1)
                or type(self.rank) is not str or self.rank not in RANKS
                or type(self.public) is not tuple
                or any(type(a) is not str for a in self.public)
                or self.public not in _DECISIONS
                or _DECISIONS[self.public][0] != self.player):
            raise GameValidationError('invalid acting-player information')

    @property
    def key(self) -> str:
        """Unambiguous selected key under the closed Kuhn action/rank alphabet."""
        return f'{self.player}:{self.rank}:' + ','.join(self.public)


def information(state: KuhnState) -> KuhnInformation:
    """Select only the acting player's legitimate information; reject other nodes."""
    if type(state) is not KuhnState or state.deal is None or state.public not in _DECISIONS:
        raise GameValidationError('selected information requires player node')
    player, _ = _DECISIONS[state.public]
    return KuhnInformation(player, state.deal[player], state.public)


class KuhnGame:
    """Deterministic pure transitions for all six deals and five terminal lines."""

    def root(self) -> KuhnState:
        """Return the single chance root."""
        return KuhnState()

    def node(self, state: KuhnState) -> Node:
        """Describe legal edges or signed terminal net-chip utilities."""
        if type(state) is not KuhnState:
            raise GameValidationError('expected KuhnState')
        if state.deal is None:
            return ChanceNode(tuple((deal, Fraction(1, 6)) for deal in DEALS))
        if state.public in _DECISIONS:
            view = information(state)
            return PlayerNode(view.player, view.key, _DECISIONS[state.public][1])
        if state.public[-1] == 'fold':
            winner = 0 if state.public[0] == 'bet' else 1
            amount = 1
        else:
            winner = 0 if RANKS.index(state.deal[0]) > RANKS.index(state.deal[1]) else 1
            amount = 1 if state.public == ('check', 'check') else 2
        first = Fraction(amount if winner == 0 else -amount)
        return TerminalNode((first, -first))

    def transition(self, state: KuhnState, action: str) -> KuhnState:
        """Apply exactly one legal edge without changing the parent or siblings."""
        node = self.node(state)
        if type(action) is not str:
            raise GameValidationError('action must be a string')
        if isinstance(node, ChanceNode):
            if action not in DEALS:
                raise GameValidationError('illegal chance outcome')
            return KuhnState(action)
        if not isinstance(node, PlayerNode) or action not in node.actions:
            raise GameValidationError('illegal or terminal action')
        return KuhnState(state.deal, state.public + (action,))
