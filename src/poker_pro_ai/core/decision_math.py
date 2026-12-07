"""Explicit terminal common-pot models and pairwise chip metrics, not strategy.

No raises, future betting, rake, side pots, betting legality or behavior inference.
All chip amounts use one caller-declared integer unit. Net EV starts *now*.
"""

from dataclasses import dataclass
from fractions import Fraction

from poker_pro_ai.core.expected_value import (
    AffineValue, BreakEven, Rational, chips, probability, rational,
)
from poker_pro_ai.core.ranges import Weight

TERMINAL = ("Net changes relative to current decision; committed chips are sunk",
            "Terminal common-pot model; no raises, future betting, rake or side pots")


@dataclass(frozen=True, slots=True)
class TerminalCall:
    """Current pot P includes the opponent's bet; C is the *additional* call cost.

    Equal eligibility for the supplied final common pot is assumed. This does not
    infer legal calls, reconcile unequal contributions or construct side pots.
    """

    current_pot: int
    call_cost: int

    def __post_init__(self) -> None:
        chips(self.current_pot, "current pot")
        chips(self.call_cost, "additional call cost")

    @classmethod
    def from_opponent_bet(cls, pot_before_bet: int, opponent_bet: int,
                          call_cost: int) -> "TerminalCall":
        """Keep pre-bet pot, opponent addition and additional hero cost explicit."""
        return cls(chips(pot_before_bet)+chips(opponent_bet), chips(call_cost))

    @property
    def final_pot(self) -> int:
        return self.current_pot+self.call_cost

    @property
    def pot_odds(self) -> Fraction:
        """Reward-to-cost ratio P/C; undefined for a free call."""
        if not self.call_cost:
            raise ValueError("Reward-to-cost pot odds are undefined at zero call cost")
        return Fraction(self.current_pot, self.call_cost)

    @property
    def break_even_equity(self) -> Fraction:
        """Call cost / resulting pot; empty pot plus zero cost is undefined."""
        if not self.final_pot:
            raise ValueError("Break-even equity is undefined for an empty free pot")
        return Fraction(self.call_cost, self.final_pot)

    @property
    def equity_model(self) -> AffineValue:
        return AffineValue(Fraction(self.final_pot), Fraction(-self.call_cost), TERMINAL+
                           ("All players eligible for the declared final common pot",))

    def value(self, equity: Weight) -> Fraction:
        return self.equity_model.at(equity)

    def equity_difference(self, equity: Weight) -> Fraction:
        return probability(equity)-self.break_even_equity


def fold_value() -> Fraction:
    """No additional chips spent or recovered: previously committed chips are sunk."""
    return Fraction(0)


def check_to_showdown(pot: int) -> AffineValue:
    """EV = equity*existing pot if checking reaches showdown without further costs."""
    return AffineValue(Fraction(chips(pot)), Fraction(0), TERMINAL+
                       ("Checking leads directly to showdown without additional contributions",))


@dataclass(frozen=True, slots=True)
class TerminalBet:
    """Heads-up bet-or-fold/call only; opponent exactly matches new bet B.

    Fold/call probabilities sum to one. Equity must be conditional on calling,
    never silently substituted by pre-bet/check equity. B=0 is allowed only as a
    mathematical degenerate model, not a declaration of a legal betting action.
    """

    pot: int
    bet: int

    def __post_init__(self) -> None:
        chips(self.pot, "existing pot")
        chips(self.bet, "matched bet")

    def equity_model(self, fold_probability: Weight) -> AffineValue:
        """Affine in called equity with the supplied response probability held fixed."""
        f = probability(fold_probability)
        return AffineValue((1-f)*(self.pot+2*self.bet), f*self.pot-(1-f)*self.bet,
                           TERMINAL+("Heads-up: opponent folds or exactly matches the new bet",
                                     "Equity conditional on call; fold probability supplied and held fixed"))

    def fold_model(self, called_equity: Weight) -> AffineValue:
        """Affine in fold probability; conditional called equity is held fixed."""
        called = self.equity_model(0).at(called_equity)
        return AffineValue(self.pot-called, called, TERMINAL+
                           ("Heads-up fold/call only; called equity supplied and held fixed",))

    def value(self, *, fold_probability: Weight, call_probability: Weight,
              called_equity: Weight) -> Fraction:
        """Both response masses are explicit and must sum to one without repair."""
        f, c = probability(fold_probability), probability(call_probability)
        if f+c != 1:
            raise ValueError("Fold and call probabilities must sum exactly to one")
        return self.equity_model(f).at(called_equity)

    def break_even_fold(self, called_equity: Weight, *, reference: Rational = 0) -> BreakEven:
        """Equality versus an explicit reference; root may be infeasible or reversed."""
        return self.fold_model(called_equity).break_even(rational(reference))


def effective_stack(first: int, second: int) -> int:
    """Remaining contestable stack of TWO specified players; no multiway inference."""
    return min(chips(first, "first stack"), chips(second, "second stack"))


def stack_to_pot(stack: int, pot: int) -> Fraction:
    """Caller explicitly chooses a remaining stack, e.g. the pairwise effective one."""
    stack, pot = chips(stack, "stack"), chips(pot, "pot")
    if not pot:
        raise ValueError("Stack-to-pot ratio is undefined for a zero pot")
    return Fraction(stack, pot)


def bet_to_pot(bet: int, pot: int) -> Fraction:
    """Bet / pot immediately before that hypothetical bet; no legal-size inference."""
    bet, pot = chips(bet, "bet"), chips(pot, "pot")
    if not pot:
        raise ValueError("Bet-to-pot ratio is undefined for a zero pot")
    return Fraction(bet, pot)


def chips_to_big_blinds(amount: int, big_blind: int) -> Fraction:
    """Allow signed net changes; blind size must be a positive integer unit count."""
    amount, big_blind = chips(amount, signed=True), chips(big_blind, "big blind")
    if not big_blind:
        raise ValueError("Big blind must be positive")
    return Fraction(amount, big_blind)
