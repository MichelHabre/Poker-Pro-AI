"""Budgeted exact and iid Monte Carlo common-pot showdown equity.

Opponent priors are independent static ranges conditioned jointly on disjoint cards.
Board completions are uniform given all holdings. No betting, rake or side pots.
"""

from bisect import bisect_right
from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
from math import lcm, log, prod, sqrt
from random import Random
from statistics import NormalDist
from typing import Literal

from poker_pro_ai.core.cards import Card, validate_cards
from poker_pro_ai.core.deck import Deck
from poker_pro_ai.core.evaluation import HandEvaluator
from poker_pro_ai.core.probability import combinations_count, nonnegative_integer
from poker_pro_ai.core.ranges import Holding, WeightedRange


class EnumerationBudgetExceeded(ValueError):
    """Exact planning refused an excessive request before evaluating any hands."""


class NoLegalJointHoldings(ValueError):
    """Opponent ranges have no mutually disjoint legal joint support."""


@dataclass(frozen=True, slots=True)
class EnumerationBudget:
    """Bound terminal outcomes AND candidate joint-assignment nodes during planning."""

    max_outcomes: int = 100000
    max_joint_nodes: int = 100000

    def __post_init__(self) -> None:
        for name, value in (("max_outcomes", self.max_outcomes), ("max_joint_nodes", self.max_joint_nodes)):
            if nonnegative_integer(value, name) == 0:
                raise ValueError("Enumeration budgets must be positive")


@dataclass(frozen=True, slots=True)
class EquityScenario:
    """Hero first, then labelled opponents (None = uniform unknown holdings).

    Known opponents use WeightedRange.known(cards). Board lengths are 0/3/4/5.
    Dead cards and board/hero cards must be physically distinct. Inputs freeze once.
    """

    hero: tuple[Card, ...]
    opponents: tuple[WeightedRange | None, ...]
    board: tuple[Card, ...] = ()
    dead: tuple[Card, ...] = ()

    def __post_init__(self) -> None:
        hero, board, dead = (validate_cards(cards) for cards in (self.hero, self.board, self.dead))
        opponents = tuple(self.opponents)
        if len(hero) != 2 or len(board) not in (0, 3, 4, 5):
            raise ValueError("Hero requires two cards; board requires zero, three, four or five")
        if not opponents or any(o is not None and not isinstance(o, WeightedRange) for o in opponents):
            raise ValueError("At least one opponent range or None is required")
        known = validate_cards(hero + board + dead)
        if len(known) + 2*len(opponents) + 5-len(board) > 52:
            raise ValueError("Not enough cards for opponents and a complete board")
        for name, value in (("hero", hero), ("board", board), ("dead", dead), ("opponents", opponents)):
            object.__setattr__(self, name, value)


@dataclass(frozen=True, slots=True)
class MonteCarloUncertainty:
    """Empirical sample variance of fractional shares, not Bernoulli win variance.

    Normal CI is omitted for n<2 or observed zero variance; the distribution-free
    Hoeffding interval remains available. Neither interval covers range-model error.
    """

    sample_variance: float | None
    standard_error: float | None
    normal_interval: tuple[float, float] | None
    hoeffding_interval: tuple[float, float]
    confidence: float
    note: str


@dataclass(frozen=True, slots=True)
class SamplingStats:
    """Attempts count independent joint proposals, including rejected collisions."""

    requested: int
    accepted: int
    attempts: int
    rejection_rate: Fraction
    strategy: str
    seed: int | None


@dataclass(frozen=True, slots=True)
class EquityResult:
    """Exact rational probabilities or exact empirical fractions for iid samples.

    Tie probability means hero shares the maximum, not that any opponents tie.
    Equity is E[1 / number of winners] when hero wins/shares, otherwise zero.
    player_equities includes hero then opponents and sums exactly to one.
    """

    win_probability: Fraction
    tie_probability: Fraction
    loss_probability: Fraction
    equity: Fraction
    player_equities: tuple[Fraction, ...]
    outcomes: int
    method: str
    assumptions: tuple[str, ...]
    complete: bool = True
    uncertainty: MonteCarloUncertainty | None = None
    sampling: SamplingStats | None = None


class SamplingExhausted(RuntimeError):
    """Attempt cap reached; partial_result is explicitly incomplete, or None."""

    def __init__(self, partial_result: EquityResult | None, attempts: int, requested: int) -> None:
        self.partial_result = partial_result
        self.attempts = attempts
        self.accepted = 0 if partial_result is None else partial_result.outcomes
        self.requested = requested
        super().__init__(f"Only {self.accepted}/{requested} samples accepted in {attempts} attempts; calculation incomplete")


@dataclass(frozen=True, slots=True)
class _Prepared:
    scenario: EquityScenario
    remaining: tuple[Card, ...]
    ranges: tuple[WeightedRange, ...]
    runout_count: int


@dataclass(frozen=True, slots=True)
class _Joint:
    hands: tuple[Holding, ...]
    weight: Fraction


class _Tickets:
    """Exact integer weighted draws; no float cumulative-mass rounding/underflow."""

    def __init__(self, weights: Sequence[Fraction]) -> None:
        denominator = lcm(*(weight.denominator for weight in weights))
        self.cumulative: list[int] = []
        total = 0
        for weight in weights:
            total += weight.numerator * (denominator // weight.denominator)
            self.cumulative.append(total)
        self.total = total

    def draw(self, rng: Random) -> int:
        return bisect_right(self.cumulative, rng.randrange(self.total))


def _prepare(scenario: EquityScenario) -> _Prepared:
    known = scenario.hero + scenario.board + scenario.dead
    remaining = Deck(excluded=known).remaining
    ranges = tuple(WeightedRange.uniform(excluded=known) if opponent is None
                   else opponent.without(known) for opponent in scenario.opponents)
    count = combinations_count(len(remaining)-2*len(ranges), 5-len(scenario.board))
    return _Prepared(scenario, remaining, ranges, count)


def _joint_plan(prepared: _Prepared, budget: EnumerationBudget, *, runouts: int) -> list[_Joint]:
    """Plan without hand evaluation; reject before silently truncating any support."""
    result: list[_Joint] = []
    nodes = 0

    def visit(hands: tuple[Holding, ...], used: frozenset[Card], weight: Fraction) -> None:
        nonlocal nodes
        if len(hands) == len(prepared.ranges):
            if (len(result)+1)*runouts > budget.max_outcomes:
                raise EnumerationBudgetExceeded("Terminal outcome budget exceeded during joint planning")
            result.append(_Joint(hands, weight))
            return
        for entry in prepared.ranges[len(hands)].entries:
            nodes += 1
            if nodes > budget.max_joint_nodes:
                raise EnumerationBudgetExceeded("Joint candidate-node budget exceeded")
            if not used.intersection(entry.cards):
                visit(hands+(entry.cards,), used.union(entry.cards), weight*entry.weight)

    visit((), frozenset(), Fraction(1))
    if not result:
        raise NoLegalJointHoldings("No mutually disjoint opponent holdings")
    return result


class _Accumulator:
    def __init__(self, players: int) -> None:
        self.mass = Fraction(0)
        self.events = [Fraction(0) for _ in range(3)]  # outright win, hero tie, hero loss
        self.shares = [Fraction(0) for _ in range(players)]
        self.square = Fraction(0)
        self.outcomes = 0

    def add(self, winners: tuple[int, ...], weight: Fraction) -> None:
        self.mass += weight
        self.outcomes += 1
        hero_share = Fraction(1, len(winners)) if 0 in winners else Fraction(0)
        self.events[0 if winners == (0,) else 1 if 0 in winners else 2] += weight
        for player in winners:
            self.shares[player] += weight/len(winners)
        self.square += weight*hero_share**2

    def result(self, method: str, *, complete: bool = True,
               sampling: SamplingStats | None = None, confidence: float = 0.95) -> EquityResult:
        shares = tuple(share/self.mass for share in self.shares)
        uncertainty = None
        if sampling is not None:
            n = self.outcomes
            variance = (float((self.square - n*shares[0]**2)/(n-1)) if n > 1 else None)
            se = sqrt(variance/n) if variance is not None else None
            mean = float(shares[0])
            alpha = 1-confidence
            radius = sqrt(log(2/alpha)/(2*n))
            bounded = (max(0.0, mean-radius), min(1.0, mean+radius))
            normal = None
            note = "iid fractional-share uncertainty conditional on supplied range model"
            if se is not None and se > 0:
                z = -NormalDist().inv_cdf(alpha/2)
                normal = (max(0.0, mean-z*se), min(1.0, mean+z*se))
            else:
                note += "; normal CI unavailable (n<2 or observed zero variance is not proof of certainty)"
            uncertainty = MonteCarloUncertainty(variance, se, normal, bounded, confidence, note)
        return EquityResult(self.events[0]/self.mass, self.events[1]/self.mass,
                            self.events[2]/self.mass, shares[0], shares, self.outcomes,
                            method, ("Independent static opponent ranges conditioned jointly on legal disjoint holdings",
                                     "Uniform unordered board runouts conditional on all holdings",
                                     "One common pot; no rake, side pots, betting or behavioral inference"),
                            complete, uncertainty, sampling)


class EquityEngine:
    """Showdown calculations via injected HandEvaluator; no concrete backend import."""

    def __init__(self, evaluator: HandEvaluator) -> None:
        self._evaluator = evaluator

    def _winners(self, scenario: EquityScenario, hands: tuple[Holding, ...], runout: tuple[Card, ...]) -> tuple[int, ...]:
        board = scenario.board + runout
        values = [self._evaluator.evaluate(cards+board).value for cards in (scenario.hero,)+hands]
        best = max(values)
        return tuple(i for i, value in enumerate(values) if value == best)

    def exact(self, scenario: EquityScenario, *, budget: EnumerationBudget = EnumerationBudget()) -> EquityResult:
        """Enumerate all legal joints/runouts with exact rational mass; no automatic MC."""
        prepared = _prepare(scenario)
        joints = _joint_plan(prepared, budget, runouts=prepared.runout_count)
        accumulator = _Accumulator(len(prepared.ranges)+1)
        for joint in joints:
            used = {card for hand in joint.hands for card in hand}
            available = tuple(card for card in prepared.remaining if card not in used)
            for runout in combinations(available, 5-len(scenario.board)):
                accumulator.add(self._winners(scenario, joint.hands, runout), joint.weight)
        return accumulator.result("exact_weighted_enumeration")

    def monte_carlo(self, scenario: EquityScenario, *, samples: int, seed: int | None = None,
                    rng: Random | None = None, max_attempts: int | None = None,
                    strategy: Literal["rejection", "enumerated_joint"] = "rejection",
                    joint_budget: EnumerationBudget = EnumerationBudget(), confidence: float = 0.95) -> EquityResult:
        """Sample iid from the legal conditioned joint, then uniform board runouts.

        Rejection proposes ALL players independently before checking collisions.
        enumerated_joint instead plans bounded exact legal joint mass and samples
        its integer tickets. Neither sequentially renormalizes later players.
        """
        if nonnegative_integer(samples, "samples") == 0:
            raise ValueError("At least one sample is required")
        if seed is not None and type(seed) is not int:
            raise ValueError("Seed must be an integer or None")
        if rng is not None and (not isinstance(rng, Random) or seed is not None):
            raise ValueError("Supply either seed or a private Random, never both")
        if strategy not in ("rejection", "enumerated_joint"):
            raise ValueError("Unknown sampling strategy")
        if isinstance(confidence, bool) or not 0 < confidence < 1:
            raise ValueError("Confidence must lie strictly between zero and one")
        attempts_limit = samples*100 if max_attempts is None else max_attempts
        if nonnegative_integer(attempts_limit, "max_attempts") == 0:
            raise ValueError("Attempt budget must be positive")
        local_rng = Random(seed) if rng is None else rng
        prepared = _prepare(scenario)
        joints: list[_Joint] | None = None
        if strategy == "enumerated_joint":
            joints = _joint_plan(prepared, joint_budget, runouts=1)
        elif prod(len(r.entries) for r in prepared.ranges) <= 10000:
            # Prove tiny impossible supports early. A planning cap is not proof of emptiness.
            try:
                _joint_plan(prepared, EnumerationBudget(10000, 100000), runouts=1)
            except EnumerationBudgetExceeded:
                pass
        joint_tickets = _Tickets([j.weight for j in joints]) if joints is not None else None
        tickets = [_Tickets([e.weight for e in r.entries]) for r in prepared.ranges]
        accumulator = _Accumulator(len(prepared.ranges)+1)
        attempts = 0
        while attempts < attempts_limit and accumulator.outcomes < samples:
            attempts += 1
            if joints is not None and joint_tickets is not None:
                hands = joints[joint_tickets.draw(local_rng)].hands
            else:
                hands = tuple(r.entries[t.draw(local_rng)].cards for r, t in zip(prepared.ranges, tickets))
            cards = tuple(card for hand in hands for card in hand)
            used = frozenset(cards)
            if len(used) != len(cards):
                continue
            available = tuple(card for card in prepared.remaining if card not in used)
            runout = tuple(local_rng.sample(available, 5-len(scenario.board)))
            accumulator.add(self._winners(scenario, hands, runout), Fraction(1))
        complete = accumulator.outcomes == samples
        stats = SamplingStats(samples, accumulator.outcomes, attempts,
                              Fraction(attempts-accumulator.outcomes, attempts), strategy, seed)
        result = (accumulator.result("monte_carlo", complete=complete, sampling=stats, confidence=confidence)
                  if accumulator.outcomes else None)
        if not complete:
            raise SamplingExhausted(result, attempts, samples)
        assert result is not None
        return result
