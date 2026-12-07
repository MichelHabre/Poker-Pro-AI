"""Independent combinatorial identities and finite-population checks."""

from fractions import Fraction
from itertools import combinations
from math import comb

import pytest

from poker_pro_ai.core.cards import Card, parse_cards, standard_cards
from poker_pro_ai.core.probability import (combinations_count, draw_completion, enumerate_runouts,
                                         hypergeometric, specified_outs_probability)


@pytest.mark.parametrize('n,k,count', [(52,2,1326),(50,3,19600),(47,2,1081),(50,5,2118760),(0,0,1),(3,4,0)])
def test_combination_references(n,k,count) -> None:
    assert combinations_count(n,k) == count


def test_nine_out_draws() -> None:
    assert draw_completion(47,9,1) == Fraction(9,47)
    assert draw_completion(47,9,2) == 1-Fraction(comb(38,2),comb(47,2))
    assert draw_completion(47,9,2,minimum_hits=2) == Fraction(comb(9,2),comb(47,2))
    assert draw_completion(0,0,0,minimum_hits=0) == 1
    assert draw_completion(47,9,2,minimum_hits=3) == 0


def test_hypergeometric_independent_small_enumeration() -> None:
    for population in range(1,9):
        for successes in range(population+1):
            for draws in range(population+1):
                samples=list(combinations(range(population),draws))
                masses=[]
                for hits in range(draws+1):
                    observed=sum(sum(card<successes for card in sample)==hits for sample in samples)
                    expected=Fraction(observed,len(samples))
                    assert hypergeometric(population,successes,draws,hits)==expected
                    masses.append(expected)
                assert sum(masses)==1


@pytest.mark.parametrize('args', [(-1,0),(1,-1),(True,0),(1,1.5)])
def test_invalid_combinations(args) -> None:
    with pytest.raises(ValueError): combinations_count(*args)


@pytest.mark.parametrize('args', [(2,3,1,0),(2,1,3,0),(-1,0,0,0),(2,1,1,-1),(True,0,0,0)])
def test_invalid_hypergeometric(args) -> None:
    with pytest.raises(ValueError): hypergeometric(*args)


def test_exact_runouts_and_physical_outs() -> None:
    known=standard_cards()[5:]
    outcomes=tuple(enumerate_runouts(known,3,max_outcomes=10))
    assert outcomes==tuple(combinations(standard_cards()[:5],3))
    assert len(outcomes)==10 and all(not set(runout)&set(known) for runout in outcomes)
    assert tuple(enumerate_runouts(standard_cards(),0))==((),)
    assert specified_outs_probability([Card(0)],known,2)==Fraction(2,5)
    with pytest.raises(ValueError): enumerate_runouts(known,3,max_outcomes=9)
    with pytest.raises(ValueError): enumerate_runouts(known,6)
    with pytest.raises(ValueError): enumerate_runouts(parse_cards('AsAs'),1)
    with pytest.raises(ValueError): specified_outs_probability([known[0]],known,1)
    with pytest.raises(ValueError): specified_outs_probability([Card(0),Card(0)],known,1)
