"""Exact bounded profile evaluation and information-set best response (ADR0011).

History diagnostics are privileged. A returned policy contains only selected keys
and actions. Provider purity/immutability obligations are inherited from FiniteGame.
"""

from dataclasses import dataclass
from fractions import Fraction
from typing import Iterable, TypeAlias

from poker_pro_ai.core.extensive_game import (
    ChanceNode, FiniteGame, GameValidationError, HistoryRecord, PlayerNode, State,
    TerminalNode, TraversalBudget, traverse,
)

History: TypeAlias = tuple[str, ...]
Partition: TypeAlias = tuple[tuple[str, int, tuple[str, ...]], ...]
Entries: TypeAlias = Iterable[tuple[str, Iterable[tuple[str, Fraction]]]]
Distribution: TypeAlias = tuple[tuple[str, Fraction], ...]


def _partition(records: tuple[HistoryRecord[State], ...]) -> Partition:
    sets: dict[str, tuple[str, int, tuple[str, ...]]] = {}
    for record in records:
        node = record.node
        if isinstance(node, PlayerNode):
            sets[node.information_set] = (node.information_set, node.player, node.actions)
    return tuple(sets.values())


@dataclass(frozen=True, init=False)
class BehavioralProfile:
    """Complete copied exact policy, bound to a validated ordered partition.

    Input is a sequence of key/distribution pairs so duplicate keys/actions remain
    detectable. Caller-owned lists are copied, never retained. No normalization.
    """

    partition: Partition
    entries: tuple[tuple[str, Distribution], ...]

    def __init__(self, game: FiniteGame[State], entries: Entries,
                 budget: TraversalBudget = TraversalBudget()) -> None:
        partition = _partition(traverse(game, budget))
        supplied: dict[str, Distribution] = {}
        try:
            for key, distribution in entries:
                if type(key) is not str or key in supplied:
                    raise GameValidationError('duplicate or invalid information key')
                copied = tuple((a, p) for a, p in distribution)
                if (any(type(a) is not str or type(p) is not Fraction or p < 0
                        for a, p in copied)
                        or len({a for a, _ in copied}) != len(copied)
                        or sum((p for _, p in copied), Fraction()) != 1):
                    raise GameValidationError('invalid exact behavioral distribution')
                supplied[key] = copied
        except (TypeError, ValueError) as error:
            raise GameValidationError('malformed complete behavioral profile') from error
        if set(supplied) != {key for key, _, _ in partition}:
            raise GameValidationError('missing or extra information sets')
        canonical: list[tuple[str, Distribution]] = []
        for key, _, actions in partition:
            values = dict(supplied[key])
            if set(values) != set(actions):
                raise GameValidationError('missing, extra or illegal action')
            canonical.append((key, tuple((a, values[a]) for a in actions)))
        object.__setattr__(self, 'partition', partition)
        object.__setattr__(self, 'entries', tuple(canonical))


@dataclass(frozen=True)
class Reach:
    """Privileged root-prefix factors, including zero-own-reach histories."""

    history: History
    r0: Fraction
    r1: Fraction
    rc: Fraction

    @property
    def full(self) -> Fraction:
        """Joint probability under the complete profile."""
        return self.r0 * self.r1 * self.rc

    def opponent_only(self, player: int) -> Fraction:
        """Exclude both responder and chance factors."""
        _player(player)
        return self.r1 if player == 0 else self.r0

    def counterfactual(self, player: int) -> Fraction:
        """Include chance and opponent, without division by own reach."""
        return self.rc * self.opponent_only(player)


@dataclass(frozen=True)
class ProfileEvaluation:
    """Exact utilities and complete privileged reach evidence."""

    utilities: tuple[Fraction, Fraction]
    terminal_mass: Fraction
    reaches: tuple[Reach, ...]


@dataclass(frozen=True)
class BestResponse:
    """Complete selected deterministic policy; aggregate action scores are exact."""

    player: int
    policy: tuple[tuple[str, str], ...]
    utility: Fraction
    action_scores: tuple[tuple[str, Distribution], ...]


@dataclass(frozen=True)
class ProfileMetrics:
    """Two-player zero-sum convention: exploitability = NashConv / 2."""

    utilities: tuple[Fraction, Fraction]
    responses: tuple[BestResponse, BestResponse]
    gains: tuple[Fraction, Fraction]
    nash_conv: Fraction
    exploitability: Fraction


def _player(player: int) -> None:
    if type(player) is not int or player not in (0, 1):
        raise GameValidationError('player must be integer 0 or 1')


def _weights(profile: BehavioralProfile) -> dict[str, dict[str, Fraction]]:
    return {key: dict(values) for key, values in profile.entries}


def _bound(records: tuple[HistoryRecord[State], ...], profile: BehavioralProfile) -> None:
    if type(profile) is not BehavioralProfile or profile.partition != _partition(records):
        raise GameValidationError('profile does not match validated partition')


def _evaluate(records: tuple[HistoryRecord[State], ...],
              profile: BehavioralProfile) -> ProfileEvaluation:
    _bound(records, profile)
    weights = _weights(profile)
    reaches: dict[History, Reach] = {(): Reach((), Fraction(1), Fraction(1), Fraction(1))}
    utilities = [Fraction(), Fraction()]
    mass = Fraction()
    for record in records:
        h, node = record.history, record.node
        reach = reaches[h]
        if isinstance(node, TerminalNode):
            mass += reach.full
            for player in (0, 1):
                utilities[player] += reach.full * node.utilities[player]
            continue
        edges = (node.outcomes if isinstance(node, ChanceNode)
                 else tuple(weights[node.information_set].items()))
        for action, probability in edges:
            factors = [reach.r0, reach.r1, reach.rc]
            factors[2 if isinstance(node, ChanceNode) else node.player] *= probability
            child = h + (action,)
            reaches[child] = Reach(child, *factors)
    if mass != 1 or sum(utilities, Fraction()) != 0:
        raise GameValidationError('terminal mass or zero-sum invariant failed')
    return ProfileEvaluation((utilities[0], utilities[1]), mass,
                             tuple(reaches[r.history] for r in records))


def evaluate_profile(game: FiniteGame[State], profile: BehavioralProfile,
                     budget: TraversalBudget = TraversalBudget()) -> ProfileEvaluation:
    """Validate every history, then sum exact terminal reach-weighted utilities."""
    return _evaluate(traverse(game, budget), profile)


def _continuations(records: tuple[HistoryRecord[State], ...],
                   weights: dict[str, dict[str, Fraction]], player: int,
                   choices: dict[str, str]) -> dict[History, Fraction]:
    values: dict[History, Fraction] = {}
    for record in reversed(records):
        h, node = record.history, record.node
        if isinstance(node, TerminalNode):
            values[h] = node.utilities[player]
        elif isinstance(node, PlayerNode) and node.player == player:
            # Unresolved earlier decisions cannot be descendants of a resolved set
            # under perfect recall. Their provisional values are never scored.
            action = choices.get(node.information_set, node.actions[0])
            values[h] = values[h + (action,)]
        else:
            edges = (node.outcomes if isinstance(node, ChanceNode)
                     else tuple(weights[node.information_set].items()))
            values[h] = sum((p * values[h + (a,)] for a, p in edges), Fraction())
    return values


def _response(game: FiniteGame[State], records: tuple[HistoryRecord[State], ...],
              profile: BehavioralProfile, player: int,
              budget: TraversalBudget) -> BestResponse:
    _player(player)
    evaluation = _evaluate(records, profile)
    reach = {r.history: r for r in evaluation.reaches}
    nodes = {r.history: r.node for r in records}
    members: dict[str, list[History]] = {}
    depths: dict[str, int] = {}
    for record in records:
        node = record.node
        if isinstance(node, PlayerNode) and node.player == player:
            members.setdefault(node.information_set, []).append(record.history)
            own_depth = 0
            for k in range(len(record.history)):
                prior = nodes[record.history[:k]]
                if isinstance(prior, PlayerNode) and prior.player == player:
                    own_depth += 1
            depths[node.information_set] = own_depth
    choices: dict[str, str] = {}
    scores: dict[str, Distribution] = {}
    weights = _weights(profile)
    for key in sorted(members, key=lambda key: -depths[key]):
        values = _continuations(records, weights, player, choices)
        actions = next(actions for k, _, actions in profile.partition if k == key)
        scored = tuple((a, sum((reach[h].counterfactual(player) * values[h + (a,)]
                                for h in members[key]), Fraction())) for a in actions)
        # Python max preserves first declared action on exact ties.
        choices[key] = max(scored, key=lambda item: item[1])[0]
        scores[key] = scored
    root_value = _continuations(records, weights, player, choices)[()]
    replacement = tuple((key, tuple((a, Fraction(int(a == choices[key])))
                                    for a, _ in dist)) if key in choices else (key, dist)
                        for key, dist in profile.entries)
    completed = BehavioralProfile(game, replacement, budget)
    attained = _evaluate(records, completed).utilities[player]
    if attained != root_value:
        raise GameValidationError('best response root re-evaluation mismatch')
    return BestResponse(player, tuple((k, choices[k]) for k in members), attained,
                        tuple((k, scores[k]) for k in members))


def best_response(game: FiniteGame[State], profile: BehavioralProfile, player: int,
                  budget: TraversalBudget = TraversalBudget()) -> BestResponse:
    """Resolve information sets by reverse own-decision depth, then verify root."""
    return _response(game, traverse(game, budget), profile, player, budget)


def profile_metrics(game: FiniteGame[State], profile: BehavioralProfile,
                    budget: TraversalBudget = TraversalBudget()) -> ProfileMetrics:
    """Compute exact unilateral gains, NashConv and half-sum exploitability."""
    records = traverse(game, budget)
    utilities = _evaluate(records, profile).utilities
    responses = (_response(game, records, profile, 0, budget),
                 _response(game, records, profile, 1, budget))
    gains = (responses[0].utility - utilities[0], responses[1].utility - utilities[1])
    if any(gain < 0 for gain in gains):
        raise GameValidationError('negative exact unilateral gain')
    nash_conv = sum(gains, Fraction())
    return ProfileMetrics(utilities, responses, gains, nash_conv, nash_conv / 2)
