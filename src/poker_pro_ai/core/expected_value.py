"""Exact discrete net-chip expectations and assumption-dependent affine models.

All net changes are relative to the current decision. Previously committed chips
are sunk. This module compares supplied numbers; it does not select poker actions.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from fractions import Fraction
from math import sqrt
from typing import Literal, TypeAlias

from poker_pro_ai.core.ranges import Weight, rational_weight

Rational: TypeAlias = int | Fraction


def rational(value: Rational, name: str = "value") -> Fraction:
    """Accept exact signed values only; chip inputs have a stricter integer port."""
    if isinstance(value, bool) or not isinstance(value, (int, Fraction)):
        raise ValueError(f"{name} must be an integer or Fraction")
    return Fraction(value)


def probability(value: Weight) -> Fraction:
    """Finite floats follow existing range semantics: their decimal str(value)."""
    result = rational_weight(value)
    if result > 1:
        raise ValueError("Probability must lie in [0, 1]")
    return result


def chips(value: int, name: str = "chips", *, signed: bool = False) -> int:
    """Integer units only: reject booleans, fractional amounts and negative stocks."""
    if type(value) is not int or (not signed and value < 0):
        raise ValueError(f"{name} must be {'a signed' if signed else 'a nonnegative'} integer")
    return value


@dataclass(frozen=True, slots=True, init=False)
class ChipDistribution:
    """Immutable (net integer chips, probability) events with mass exactly one.

    Zero-probability events and repeated chip outcomes are allowed. Empty, negative
    or non-unit mass is invalid; no normalization or float-tolerance repair occurs.
    """

    events: tuple[tuple[int, Fraction], ...]

    def __init__(self, events: Iterable[tuple[int, Weight]]) -> None:
        values = tuple((chips(x, "net chips", signed=True), probability(p)) for x, p in events)
        if not values or sum((p for _, p in values), Fraction()) != 1:
            raise ValueError("A nonempty distribution must have total probability exactly one")
        object.__setattr__(self, "events", values)

    @property
    def mean(self) -> Fraction:
        """Expected net chip change at this decision point."""
        return sum((x*p for x, p in self.events), Fraction())

    @property
    def variance(self) -> Fraction:
        """Population outcome variance in squared chip units, not estimator variance."""
        mean = self.mean
        return sum((p*(x-mean)**2 for x, p in self.events), Fraction())

    @property
    def standard_deviation(self) -> float:
        """Approximate square root; exact variance remains available for large values."""
        try:
            return sqrt(self.variance)
        except OverflowError as exc:
            raise ValueError("Variance exceeds floating-point reporting capacity") from exc


@dataclass(frozen=True, slots=True)
class BreakEven:
    """Equality boundary, not a recommendation or an inequality threshold.

    A unique root may lie outside [0,1]. 'always'/'never' describe equality for a
    constant model. The model's slope determines the direction of any inequality.
    """

    kind: Literal["unique", "always", "never"]
    probability: Fraction | None

    @property
    def feasible(self) -> bool:
        return self.kind == "always" or (self.probability is not None and 0 <= self.probability <= 1)


@dataclass(frozen=True, slots=True)
class SensitivityPoint:
    probability: Fraction
    net_value: Fraction


@dataclass(frozen=True, slots=True)
class AffineValue:
    """Net EV a*p+b for an explicitly supplied probability, a,b in chip units."""

    slope: Fraction
    intercept: Fraction
    assumptions: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "slope", rational(self.slope, "slope"))
        object.__setattr__(self, "intercept", rational(self.intercept, "intercept"))
        if isinstance(self.assumptions, str):
            raise ValueError("Assumptions require a sequence of statements, not one string")
        assumptions = tuple(self.assumptions)
        if any(not isinstance(a, str) or not a.strip() for a in assumptions):
            raise ValueError("Assumptions must be nonempty text")
        object.__setattr__(self, "assumptions", assumptions)

    def at(self, p: Weight) -> Fraction:
        return self.slope*probability(p)+self.intercept

    def break_even(self, reference: Rational = 0) -> BreakEven:
        """Solve equality to a separately supplied net reference; never clamp roots."""
        target = rational(reference, "reference")
        if not self.slope:
            return BreakEven("always" if self.intercept == target else "never", None)
        return BreakEven("unique", (target-self.intercept)/self.slope)

    def interval(self, lower: Weight, upper: Weight) -> tuple[Fraction, Fraction]:
        """Exact interval image, including negative slopes; not a confidence claim."""
        lo, hi = probability(lower), probability(upper)
        if lo > hi:
            raise ValueError("Interval endpoints must be ordered")
        x, y = self.at(lo), self.at(hi)
        return min(x, y), max(x, y)

    def difference(self, reference: "AffineValue") -> "AffineValue":
        """Difference for an explicitly shared probability parameter, not independent errors.

        Caller must establish that the SAME parameter has the intended meaning in
        both supplied models; this never equates pre-bet and conditional equity.
        """
        return AffineValue(self.slope-reference.slope, self.intercept-reference.intercept,
                           self.assumptions+reference.assumptions+
                           ("Caller explicitly shares the same probability parameter across both models",))

    def sensitivity(self, values: Iterable[Weight]) -> tuple[SensitivityPoint, ...]:
        """Evaluate supplied assumptions in input order, without optimizing them."""
        return tuple(SensitivityPoint(probability(p), self.at(p)) for p in values)


@dataclass(frozen=True, slots=True)
class ValueComparison:
    difference: Fraction
    relation: Literal["greater", "equal", "less"]


def compare_values(value: Rational, reference: Rational) -> ValueComparison:
    """Compare two hypothetical net expectations with the same reference point."""
    difference = rational(value)-rational(reference)
    return ValueComparison(difference, "greater" if difference > 0 else "less" if difference < 0 else "equal")


def break_even_probability(loss: int, gain: int) -> Fraction:
    """Probability of +gain vs -loss giving zero EV; both magnitudes nonnegative."""
    loss, gain = chips(loss, "loss"), chips(gain, "gain")
    if loss+gain == 0:
        raise ValueError("Both outcomes zero: every probability breaks even")
    return Fraction(loss, loss+gain)
