"""Exact arithmetic, independent ticket moments and boundary validation."""

from dataclasses import FrozenInstanceError
from fractions import Fraction as F
from itertools import product
from math import isclose

import pytest

from poker_pro_ai.core.expected_value import (
    AffineValue, ChipDistribution, break_even_probability, compare_values, probability,
)
from tests.reference.decision_payoffs import ticket_moments


def test_distribution_mean_variance_and_signed_outcomes() -> None:
    d = ChipDistribution([(-50, F(1, 2)), (0, F(1, 4)), (150, F(1, 4))])
    assert d.mean == F(25, 2)
    assert d.variance == F(26875, 4)
    assert isclose(d.standard_deviation, float(d.variance)**0.5)
    assert (d.mean, d.variance) == ticket_moments((-50, -50, 0, 150))


def test_all_small_ticket_distributions_match_independent_statistics() -> None:
    for outcomes in product((-3, 0, 2, 7), repeat=4):
        distribution = ChipDistribution((x, F(1, 4)) for x in outcomes)
        assert (distribution.mean, distribution.variance) == ticket_moments(outcomes)
        assert sum(p for _, p in distribution.events) == 1


@pytest.mark.parametrize('outcome', [-200, 0, 175])
def test_degenerate_and_zero_probability(outcome: int) -> None:
    d = ChipDistribution([(outcome, 1), (999999, 0)])
    assert d.mean == outcome and d.variance == 0 and d.standard_deviation == 0


def test_freezes_input_and_requires_integer_chip_units() -> None:
    events = [(5, F(1))]
    d = ChipDistribution(events)
    events.clear()
    assert d.events == ((5, F(1)),)
    with pytest.raises(FrozenInstanceError):
        d.events = ()


@pytest.mark.parametrize('events', [[], [(5, 0)], [(5, F(1, 2))], [(5, 2)],
    [(1, F(2, 3)), (2, F(2, 3))], [(1, -1), (2, 2)], [(1, True)],
    [(1, float('nan'))], [(1, float('inf'))], [(1, '1')], [(True, 1)],
    [(1.0, 1)], [(F(1, 2), 1)], [(1, 1, 2)], [(1, 0.9999999999999999)]])
def test_invalid_distributions_are_not_normalized(events: object) -> None:
    with pytest.raises((ValueError, TypeError)):
        ChipDistribution(events)


def test_decimal_float_probability_convention_is_explicit() -> None:
    d = ChipDistribution([(1, 0.1), (2, 0.2), (3, 0.7)])
    assert d.mean == F(13, 5)
    assert probability(0.1) == F(1, 10)
    with pytest.raises(ValueError):
        ChipDistribution([(1, 0.1+0.2), (2, 0.7)])


@pytest.mark.parametrize('bad', [True, -1, F(3, 2), float('inf'), float('-inf'), float('nan'), '0.5', None])
def test_invalid_probabilities(bad: object) -> None:
    with pytest.raises(ValueError):
        probability(bad)


def test_scaling_of_mean_variance_and_standard_deviation() -> None:
    d = ChipDistribution([(-7, F(1, 3)), (5, F(2, 3))])
    scaled = ChipDistribution([(x*100, p) for x, p in d.events])
    assert scaled.mean == 100*d.mean
    assert scaled.variance == 10000*d.variance
    assert scaled.standard_deviation == pytest.approx(100*d.standard_deviation)


def test_large_rational_expectations_keep_exact_values() -> None:
    d = ChipDistribution([(-10**500, F(1, 2)), (10**500, F(1, 2))])
    assert d.mean == 0 and d.variance == 10**1000
    with pytest.raises(ValueError, match='reporting capacity'):
        _ = d.standard_deviation


@pytest.mark.parametrize('slope,intercept,reference,root,feasible', [
    (200, -50, 0, F(1, 4), True), (-150, 100, 0, F(2, 3), True),
    (10, 0, 25, F(5, 2), False), (10, 10, 0, F(-1), False),
    (10, 0, 10, F(1), True), (10, 0, 0, F(0), True)])
def test_boundaries_are_exact_not_clamped(slope: int, intercept: int, reference: int,
                                        root: F, feasible: bool) -> None:
    m = AffineValue(F(slope), F(intercept))
    boundary = m.break_even(reference)
    assert boundary.kind == 'unique' and boundary.probability == root
    assert boundary.feasible is feasible
    if feasible:
        assert m.at(root) == reference


def test_parallel_indifference_and_no_equality() -> None:
    m = AffineValue(F(0), F(7))
    assert m.break_even(7).kind == 'always' and m.break_even(7).feasible
    assert m.break_even(8).kind == 'never' and not m.break_even(8).feasible


def test_affine_sensitivity_and_interval_order() -> None:
    model = AffineValue(F(-20), F(9))
    points = model.sensitivity([0, F(1, 4), 1])
    assert tuple(p.net_value for p in points) == (9, 4, -11)
    assert model.interval(F(1, 4), F(3, 4)) == (-6, 4)
    assert model.interval(0, 0) == (9, 9)
    with pytest.raises(ValueError):
        model.interval(F(3, 4), F(1, 4))


@pytest.mark.parametrize('value,reference,relation', [(3, 2, 'greater'), (-3, -2, 'less'), (F(1, 3), F(1, 3), 'equal')])
def test_explicit_alternative_comparison(value: F, reference: F, relation: str) -> None:
    c = compare_values(value, reference)
    assert c.relation == relation and c.difference == value-reference


@pytest.mark.parametrize('loss,gain,result', [(50, 150, F(1, 4)), (50, 100, F(1, 3)), (0, 5, F(0)), (5, 0, F(1))])
def test_binary_break_even(loss: int, gain: int, result: F) -> None:
    assert break_even_probability(loss, gain) == result
    assert ChipDistribution([(gain, result), (-loss, 1-result)]).mean == 0


@pytest.mark.parametrize('loss,gain', [(0, 0), (-1, 5), (1, -5), (True, 2), (F(1, 2), 5)])
def test_invalid_binary_break_even(loss: int, gain: int) -> None:
    with pytest.raises(ValueError):
        break_even_probability(loss, gain)


@pytest.mark.parametrize('slope,intercept', [(float('nan'), 0), (0, float('inf')), (True, 1), (0.5, 0)])
def test_affine_coefficients_must_be_exact(slope: object, intercept: object) -> None:
    with pytest.raises(ValueError):
        AffineValue(slope, intercept)


def test_shared_parameter_model_indifference() -> None:
    # Explicit hypothetical alternatives with the same supplied parameter.
    left = AffineValue(F(200), F(-50), ("shared hypothetical event probability",))
    right = AffineValue(F(100), F(0))
    difference = left.difference(right)
    assert difference.break_even().probability == F(1, 2)
    for p in (F(0), F(1, 2), F(1)):
        assert difference.at(p) == compare_values(left.at(p), right.at(p)).difference
    assert difference.at(F(1, 2)) == 0


@pytest.mark.parametrize('assumptions', ['one string', ('',), (3,)])
def test_assumption_metadata_is_unambiguous(assumptions: object) -> None:
    with pytest.raises(ValueError):
        AffineValue(F(1), F(0), assumptions)
