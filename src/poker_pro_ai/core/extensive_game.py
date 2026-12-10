"""Exact contract v1 and bounded structural validation for finite zero-sum games.

Histories are edge sequences, not globally deduplicated states. Callbacks are trusted
pure terminating operations; these budgets do not sandbox arbitrary Python code.
"""

from dataclasses import dataclass
from fractions import Fraction
from typing import Generic, Hashable, Protocol, TypeAlias, TypeVar


class GameValidationError(ValueError):
    """A contract, cycle, information partition or recall invariant is invalid."""


class TraversalBudgetError(GameValidationError):
    """A complete result could not be produced within explicit traversal limits."""


def _labels(values: tuple[str, ...]) -> None:
    if (type(values) is not tuple or not values
            or any(type(v) is not str or not v for v in values)
            or len(set(values)) != len(values)):
        raise GameValidationError('expected nonempty tuple of unique nonempty labels')


@dataclass(frozen=True)
class ChanceNode:
    """Ordered labeled chance outcomes; zero-weight edges are structural edges."""

    outcomes: tuple[tuple[str, Fraction], ...]

    def __post_init__(self) -> None:
        if (type(self.outcomes) is not tuple or not self.outcomes
                or any(type(pair) is not tuple or len(pair) != 2
                       for pair in self.outcomes)):
            raise GameValidationError('expected tuple of (label, Fraction) outcomes')
        _labels(tuple(label for label, _ in self.outcomes))
        if (any(type(p) is not Fraction or p < 0 for _, p in self.outcomes)
                or sum((p for _, p in self.outcomes), Fraction()) != 1):
            raise GameValidationError('chance mass must be exact, nonnegative and sum to one')


@dataclass(frozen=True)
class PlayerNode:
    """Selected information-set identifier, actor and ordered legal actions."""

    player: int
    information_set: str
    actions: tuple[str, ...]

    def __post_init__(self) -> None:
        if type(self.player) is not int or self.player not in (0, 1):
            raise GameValidationError('player must be integer 0 or 1')
        if type(self.information_set) is not str or not self.information_set:
            raise GameValidationError('information-set identifier must be nonempty string')
        _labels(self.actions)


@dataclass(frozen=True)
class TerminalNode:
    """Signed net utilities for players 0 and 1, in a declared game unit."""

    utilities: tuple[Fraction, Fraction]

    def __post_init__(self) -> None:
        if (type(self.utilities) is not tuple or len(self.utilities) != 2
                or any(type(u) is not Fraction for u in self.utilities)
                or sum(self.utilities, Fraction()) != 0):
            raise GameValidationError('expected two exact zero-sum utilities')


Node: TypeAlias = ChanceNode | PlayerNode | TerminalNode
State = TypeVar('State', bound=Hashable)


class FiniteGame(Protocol[State]):
    """Pure immutable-state game port. State equality must capture game progress."""

    def root(self) -> State:
        """Return the unique root state."""
        ...

    def node(self, state: State) -> Node:
        """Describe a reachable state's ordered legal edges or terminal utilities."""
        ...

    def transition(self, state: State, action: str) -> State:
        """Return a new reachable state; reject illegal actions and terminal steps."""
        ...


@dataclass(frozen=True)
class TraversalBudget:
    """Inclusive maxima; root consumes one node at depth zero."""

    max_nodes: int = 256
    max_depth: int = 8
    max_edges: int = 16

    def __post_init__(self) -> None:
        for value, minimum in ((self.max_nodes, 1), (self.max_depth, 0),
                               (self.max_edges, 0)):
            if type(value) is not int or value < minimum:
                raise GameValidationError('invalid traversal budget')


@dataclass(frozen=True)
class HistoryRecord(Generic[State]):
    """Privileged structural evidence, never a selected player observation."""

    history: tuple[str, ...]
    state: State
    node: Node


Remembered: TypeAlias = tuple[tuple[str, str], ...]


def traverse(game: FiniteGame[State],
             budget: TraversalBudget = TraversalBudget()) -> tuple[HistoryRecord[State], ...]:
    """Validate all histories/partitions/recall in deterministic depth-first order.

    Raises on any truncation or defect; never returns a partial success. Equality
    against current ancestors rejects cycles while retaining sibling transpositions.
    """
    if type(budget) is not TraversalBudget:
        raise GameValidationError('expected TraversalBudget')
    stack: list[tuple[State, tuple[str, ...], frozenset[State],
                      tuple[Remembered, Remembered]]] = [
        (game.root(), (), frozenset(), ((), ()))]
    records: list[HistoryRecord[State]] = []
    partitions: dict[str, tuple[int, tuple[str, ...], Remembered]] = {}
    while stack:
        state, history, ancestors, memories = stack.pop()
        if len(records) >= budget.max_nodes or len(history) > budget.max_depth:
            raise TraversalBudgetError('history node or depth limit exceeded')
        try:
            if state in ancestors:
                raise GameValidationError('cycle on current path')
            next_ancestors = ancestors | {state}
        except TypeError as error:
            raise GameValidationError('states must be immutable hashable values') from error
        node = game.node(state)
        if type(node) not in (ChanceNode, PlayerNode, TerminalNode):
            raise GameValidationError('unsupported node type')
        records.append(HistoryRecord(history, state, node))
        if isinstance(node, TerminalNode):
            continue
        actions = (tuple(a for a, _ in node.outcomes)
                   if isinstance(node, ChanceNode) else node.actions)
        if len(actions) > budget.max_edges:
            raise TraversalBudgetError('outgoing edge limit exceeded')
        if isinstance(node, PlayerNode):
            signature = (node.player, node.actions, memories[node.player])
            previous = partitions.setdefault(node.information_set, signature)
            if previous[:2] != signature[:2]:
                raise GameValidationError('inconsistent information-set actor or actions')
            if previous[2] != signature[2]:
                raise GameValidationError('imperfect recall')
        # Reverse push preserves the declared edge order in iterative DFS.
        for action in reversed(actions):
            child_memories = memories
            if isinstance(node, PlayerNode):
                updated = memories[node.player] + ((node.information_set, action),)
                child_memories = ((updated, memories[1]) if node.player == 0
                                  else (memories[0], updated))
            # Check immediate resource limits before calling an unneeded transition.
            if len(history) >= budget.max_depth:
                raise TraversalBudgetError('depth limit exceeded')
            if len(records) + len(stack) + 1 > budget.max_nodes:
                raise TraversalBudgetError('history node limit exceeded')
            child = game.transition(state, action)
            stack.append((child, history + (action,), next_ancestors, child_memories))
    return tuple(records)
