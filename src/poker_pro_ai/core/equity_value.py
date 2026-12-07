"""Affine EV views of precomputed EquityResult objects; never recompute equity.

Sampling error is propagated conditional on *fixed* supplied model coefficients.
Uncertainty in ranges, folding frequencies, pots or costs is not estimated here.
"""

from dataclasses import dataclass
from fractions import Fraction
from math import isclose, isfinite

from poker_pro_ai.core.equity import EquityResult, MonteCarloUncertainty
from poker_pro_ai.core.expected_value import AffineValue, probability
from poker_pro_ai.core.probability import nonnegative_integer


@dataclass(frozen=True, slots=True)
class EVSamplingUncertainty:
    """Outcome sample variance in chips²; SE/intervals concern estimated mean EV."""

    sample_variance: float | None
    standard_error: float | None
    normal_interval: tuple[float, float] | None
    hoeffding_interval: tuple[float, float]
    confidence: float
    note: str


@dataclass(frozen=True, slots=True)
class EquityValuation:
    """Source identity retains exact/estimated method, completion and assumptions."""

    net_value: Fraction
    model: AffineValue
    source: EquityResult
    uncertainty: EVSamplingUncertainty | None

    @property
    def assumptions(self) -> tuple[str, ...]:
        return self.source.assumptions+self.model.assumptions+(
            "Model coefficients fixed; opponent-behavior/range-model uncertainty not quantified",)


def _finite(value: float, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value):
        raise ValueError(f"{name} must be finite")
    return value


def _validate_uncertainty(u: MonteCarloUncertainty, equity: Fraction, outcomes: int) -> None:
    if not 0 < _finite(u.confidence, "confidence") < 1:
        raise ValueError("Confidence must be strictly between zero and one")
    for value in (u.sample_variance, u.standard_error):
        if value is not None and _finite(value, "sampling moment") < 0:
            raise ValueError("Sampling moments must be nonnegative")
    if outcomes == 1:
        if u.sample_variance is not None or u.standard_error is not None or u.normal_interval is not None:
            raise ValueError("One sample has no empirical variance, SE or normal interval")
    else:
        if u.sample_variance is None or u.standard_error is None:
            raise ValueError("Multiple samples require empirical variance and SE")
        if not isclose(u.standard_error, (u.sample_variance/outcomes)**0.5, rel_tol=1e-12, abs_tol=0.0):
            raise ValueError("Standard error must match variance and accepted sample count")
        if u.standard_error == 0 and u.normal_interval is not None:
            raise ValueError("Observed zero variance cannot supply a normal interval")
    for interval in (u.normal_interval, u.hoeffding_interval):
        if interval is not None:
            lo, hi = interval
            if not 0 <= _finite(lo, "lower bound") <= float(equity) <= _finite(hi, "upper bound") <= 1:
                raise ValueError("Equity intervals must be ordered within [0,1] and contain the estimate")


def _validate_source(result: EquityResult, allow_incomplete: bool) -> None:
    """Check boundary invariants; this is not a revalidation of the source experiment."""
    if type(allow_incomplete) is not bool or type(result.complete) is not bool:
        raise ValueError("Completion flags must be booleans")
    if not result.complete and not allow_incomplete:
        raise ValueError("Incomplete equity is rejected; partial estimates require explicit opt-in")
    events = tuple(probability(p) for p in (result.win_probability, result.tie_probability, result.loss_probability))
    equity = probability(result.equity)
    shares = tuple(probability(p) for p in result.player_equities)
    if sum(events) != 1 or len(shares) < 2 or sum(shares) != 1 or shares[0] != equity:
        raise ValueError("EquityResult probability/share conservation failed")
    if not events[0]+events[1]/len(shares) <= equity <= events[0]+events[1]/2:
        raise ValueError("Fractional equity is inconsistent with win/tie probabilities")
    if nonnegative_integer(result.outcomes, "outcomes") == 0:
        raise ValueError("Equity needs at least one evaluated outcome")
    if result.method == "exact_weighted_enumeration":
        if not result.complete or result.sampling is not None or result.uncertainty is not None:
            raise ValueError("Exact equity must be complete without sampling metadata")
    elif result.method == "monte_carlo":
        s, u = result.sampling, result.uncertainty
        if s is None or u is None:
            raise ValueError("Monte Carlo equity requires sampling and uncertainty metadata")
        for name, count in (("accepted", s.accepted), ("attempts", s.attempts), ("requested", s.requested)):
            nonnegative_integer(count, name)
        if not 0 < s.accepted <= s.requested or s.attempts < s.accepted or s.accepted != result.outcomes:
            raise ValueError("Inconsistent sample counts")
        if result.complete != (s.accepted == s.requested):
            raise ValueError("Sampling completion flag conflicts with sample counts")
        if probability(s.rejection_rate) != Fraction(s.attempts-s.accepted, s.attempts):
            raise ValueError("Inconsistent rejection rate")
        _validate_uncertainty(u, equity, result.outcomes)
    else:
        raise ValueError("Unsupported equity method; do not relabel an estimate as exact")


def value_equity(result: EquityResult, model: AffineValue, *,
                 allow_incomplete: bool = False) -> EquityValuation:
    """Use expected fractional pot share, preserving all source provenance.

    For Y=a*X+b: sample variance scales by a², SE by |a|, and interval
    endpoints by the affine map (reordered when a<0). No independence assumption
    between hypothetical alternatives or new estimate of behavioral error is made.
    """
    _validate_source(result, allow_incomplete)
    uncertainty = None
    u = result.uncertainty
    if u is not None:
        try:
            a, b = float(model.slope), float(model.intercept)
            _finite(a, "slope")
            _finite(b, "intercept")
            variance = None if u.sample_variance is None else _finite(a*a*u.sample_variance, "EV variance")
            se = None if u.standard_error is None else _finite(abs(a)*u.standard_error, "EV standard error")

            def transform(bounds: tuple[float, float]) -> tuple[float, float]:
                x, y = (_finite(a*p+b, "EV interval endpoint") for p in bounds)
                return min(x, y), max(x, y)

            normal = None if u.normal_interval is None else transform(u.normal_interval)
            uncertainty = EVSamplingUncertainty(variance, se, normal, transform(u.hoeffding_interval),
                                               u.confidence, u.note+"; affine net-chip transform with fixed coefficients")
        except OverflowError as exc:
            raise ValueError("EV sampling uncertainty exceeds floating-point reporting capacity") from exc
    return EquityValuation(model.at(result.equity), model, result, uncertainty)
