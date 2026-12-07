"""Exact range mass, class conventions and blockers."""

from dataclasses import FrozenInstanceError
from fractions import Fraction

import pytest

from poker_pro_ai.core.cards import parse_cards, starting_class, standard_cards
from poker_pro_ai.core.ranges import WeightedRange


def test_physical_normalization_and_blockers() -> None:
    r=WeightedRange([(parse_cards('AsKh'),2),(parse_cards('AcKd'),Fraction(1,2)),(parse_cards('2c3d'),0)])
    assert len(r.entries)==2
    assert sorted(e.weight for e in r.entries)==[Fraction(1,5),Fraction(4,5)]
    remaining=r.without(parse_cards('As'))
    assert len(remaining.entries)==1 and remaining.entries[0].weight==1
    with pytest.raises(FrozenInstanceError): r.entries=()
    assert len(WeightedRange.uniform().entries)==1326
    assert len(WeightedRange.uniform(excluded=parse_cards('AsKd')).entries)==1225


@pytest.mark.parametrize('weight', [-1,float('nan'),float('inf'),float('-inf'),True,'1'])
def test_invalid_weights(weight) -> None:
    with pytest.raises(ValueError): WeightedRange([(parse_cards('AsKh'),weight)])


def test_float_and_tiny_rational_weights_are_preserved() -> None:
    r=WeightedRange([(parse_cards('AsKh'),0.1),(parse_cards('AcKd'),0.2)])
    assert {e.weight for e in r.entries}=={Fraction(1,3),Fraction(2,3)}
    r=WeightedRange([(parse_cards('AsKh'),Fraction(1,10**400)),(parse_cards('AcKd'),1)])
    assert all(e.weight>0 for e in r.entries)


def test_class_conventions_and_all_classes() -> None:
    for mode, expected in [('per_class',Fraction(1,2)),('per_combination',Fraction(3,5))]:
        r=WeightedRange.from_classes({'AA':1,'AKs':1},weight_mode=mode)
        assert len(r.entries)==10
        assert sum(e.weight for e in r.entries if starting_class(e.cards)=='AA')==expected
    from poker_pro_ai.core.cards import starting_classes
    r=WeightedRange.from_classes(dict.fromkeys(starting_classes(),1),weight_mode='per_combination')
    assert len(r.entries)==1326 and {e.weight for e in r.entries}=={Fraction(1,1326)}
    # Removing one ace leaves AA mass reduced by half, not reassigned per surviving class.
    r=WeightedRange.from_classes({'AA':1,'KK':1},weight_mode='per_class').without(parse_cards('As'))
    assert sum(e.weight for e in r.entries if starting_class(e.cards)=='AA')==Fraction(1,3)


@pytest.mark.parametrize('entries', [[],[(parse_cards('AsKh'),0)],[(parse_cards('As'),1)],
    [(parse_cards('AsKh'),1),(parse_cards('KhAs'),0)]])
def test_empty_invalid_and_duplicate_ranges(entries) -> None:
    with pytest.raises(ValueError): WeightedRange(entries)


def test_invalid_classes_and_empty_blocked_range() -> None:
    for name in ['AK','KAs','AAs','XX']:
        with pytest.raises(ValueError): WeightedRange.from_classes({name:1},weight_mode='per_class')
    with pytest.raises(ValueError): WeightedRange.from_classes({'AA':1},weight_mode='ambiguous')
    with pytest.raises(ValueError): WeightedRange.known(parse_cards('AsKh')).without(parse_cards('As'))
    with pytest.raises(ValueError): WeightedRange.uniform(excluded=standard_cards()[:51])
