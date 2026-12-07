"""Decision-point bookkeeping checked by independent terminal event settlements."""

from fractions import Fraction as F
from itertools import product

import pytest

from poker_pro_ai.core.decision_math import (
    TerminalCall, TerminalBet, fold_value, check_to_showdown, effective_stack,
    stack_to_pot, bet_to_pot, chips_to_big_blinds,
)
from poker_pro_ai.core.expected_value import compare_values
from tests.reference.decision_payoffs import bet_tickets, call_tickets


def test_required_call_example_and_sunk_cost_reference() -> None:
    call = TerminalCall.from_opponent_bet(100, 50, 50)
    assert call.current_pot == 150 and call.call_cost == 50 and call.final_pot == 200
    assert call.pot_odds == 3 and call.break_even_equity == F(1, 4)
    assert call.value(F(2, 5)) == 30
    assert call.value(F(1, 4)) == 0
    assert call.value(0) == -50 and call.value(1) == 150
    assert call.equity_difference(F(2, 5)) == F(3, 20)
    assert fold_value() == 0  # Previously invested chips are not charged again.
    assert call.value(F(2, 5)) == call_tickets(150, 50, (1, 1, 0, 0, 0))


def test_small_call_grid_independent_cashflows_and_monotonicity() -> None:
    for pot, cost in product(range(7), repeat=2):
        call = TerminalCall(pot, cost)
        values = []
        for wins in range(7):
            e = F(wins, 6)
            value = call.value(e)
            assert value == call_tickets(pot, cost, (1,)*wins+(0,)*(6-wins))
            values.append(value)
        assert values == sorted(values)
        if pot+cost:
            assert call.value(call.break_even_equity) == 0
        for k in (2, 3, 4, 6):
            assert call.value(F(1, k)) == call_tickets(pot, cost, (k,))


def test_chip_scaling_for_call_bet_thresholds_and_sensitivity() -> None:
    for scale in (1, 3, 1000):
        call = TerminalCall(150*scale, 50*scale)
        bet = TerminalBet(100*scale, 50*scale)
        assert call.break_even_equity == F(1, 4)
        assert call.pot_odds == 3
        assert call.value(F(2, 5)) == 30*scale
        assert bet.break_even_fold(0).probability == F(1, 3)
        assert tuple(p.net_value for p in call.equity_model.sensitivity([0, F(1, 4), 1])) == (-50*scale, 0, 150*scale)


def test_zero_cost_and_zero_pot_are_explicit() -> None:
    free = TerminalCall(100, 0)
    assert free.break_even_equity == 0 and free.value(F(2, 5)) == 40
    with pytest.raises(ValueError):
        _ = free.pot_odds
    empty = TerminalCall(0, 0)
    assert empty.value(1) == 0
    with pytest.raises(ValueError):
        _ = empty.break_even_equity
    assert TerminalCall(0, 50).break_even_equity == 1
    assert TerminalCall(0, 50).value(1) == 0


def test_bluff_boundary_and_check_reference() -> None:
    bet = TerminalBet(100, 50)
    assert bet.break_even_fold(0).probability == F(1, 3)
    assert bet.value(fold_probability=F(1, 3), call_probability=F(2, 3), called_equity=0) == 0
    check = check_to_showdown(100).at(F(2, 5))
    assert check == 40  # Not zero, and not assumed equal to equity conditional on a call.
    boundary = bet.break_even_fold(0, reference=check)
    assert boundary.probability == F(3, 5)
    assert compare_values(bet.fold_model(0).at(F(3, 5)), check).relation == 'equal'


def test_response_and_called_equity_are_separate_supplied_assumptions() -> None:
    bet = TerminalBet(100, 50)
    # Half the tickets fold; among called tickets one wins, one loses, one ties three ways.
    called_e = F(1, 3)*(1+F(1, 3))
    assert bet.value(fold_probability=F(1, 2), call_probability=F(1, 2), called_equity=called_e) == bet_tickets(100, 50, 3, (1, 0, 3))
    # A different bet gets its own explicitly supplied response assumptions.
    other = TerminalBet(100, 75)
    assert other.value(fold_probability=F(1, 4), call_probability=F(3, 4), called_equity=F(1, 3)) == bet_tickets(100, 75, 1, (1, 0, 0))


def test_small_bet_grid_independent_settlement() -> None:
    for pot, bet, folds, wins in product(range(4), range(4), range(4), range(4)):
        model = TerminalBet(pot, bet)
        n = folds+3
        f, e = F(folds, n), F(wins, 3)
        expected = bet_tickets(pot, bet, folds, (1,)*wins+(0,)*(3-wins))
        assert model.value(fold_probability=f, call_probability=1-f, called_equity=e) == expected
        assert model.fold_model(e).at(f) == expected


def test_fold_boundaries_can_reverse_or_be_infeasible() -> None:
    model = TerminalBet(100, 50)
    assert model.fold_model(1).slope < 0  # Called full equity is worth more than a fold.
    assert model.break_even_fold(1).probability == 3
    assert not model.break_even_fold(1).feasible
    assert model.break_even_fold(F(3, 4), reference=100).kind == 'always'
    assert model.break_even_fold(F(3, 4), reference=0).kind == 'never'
    assert TerminalBet(0, 0).break_even_fold(0).kind == 'always'


@pytest.mark.parametrize('f,c', [(0, 0), (1, 1), (F(1, 3), F(1, 3)), (-1, 2), (0.1+0.2, 0.7)])
def test_invalid_response_distributions_are_not_normalized(f: F, c: F) -> None:
    with pytest.raises(ValueError):
        TerminalBet(100, 50).value(fold_probability=f, call_probability=c, called_equity=0)


def test_pairwise_metrics_and_signed_blind_conversion() -> None:
    assert effective_stack(90, 250) == effective_stack(250, 90) == 90
    assert effective_stack(0, 100) == 0
    assert stack_to_pot(effective_stack(90, 250), 60) == F(3, 2)
    assert bet_to_pot(50, 100) == F(1, 2)
    assert chips_to_big_blinds(-75, 50) == F(-3, 2)
    assert chips_to_big_blinds(0, 50) == 0
    with pytest.raises(TypeError):
        effective_stack(10, 20, 30)  # No ambiguous global multiway effective stack.


@pytest.mark.parametrize('bad', [-1, True, 1.0, F(1, 2), float('nan'), float('inf'), '5'])
def test_invalid_chip_stocks_and_pots(bad: object) -> None:
    for operation in (lambda: TerminalCall(bad, 5), lambda: TerminalCall(5, bad),
                      lambda: TerminalBet(bad, 5), lambda: TerminalBet(5, bad),
                      lambda: effective_stack(bad, 5), lambda: stack_to_pot(bad, 5),
                      lambda: bet_to_pot(bad, 5), lambda: chips_to_big_blinds(5, bad),
                      lambda: check_to_showdown(bad), lambda: TerminalCall.from_opponent_bet(5, bad, 5)):
        with pytest.raises(ValueError):
            operation()


@pytest.mark.parametrize('operation', [lambda: stack_to_pot(5, 0), lambda: bet_to_pot(5, 0), lambda: chips_to_big_blinds(5, 0)])
def test_zero_metric_denominators(operation: object) -> None:
    with pytest.raises(ValueError):
        operation()
