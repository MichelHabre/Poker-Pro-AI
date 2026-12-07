"""Card encoding, strict boundaries, and exact preflop combinatorics."""

from collections import Counter
from dataclasses import FrozenInstanceError
from math import comb

import pytest

from poker_pro_ai.core.cards import (
    Card, Rank, Suit, parse_cards, serialize_cards, standard_cards,
    starting_class, starting_classes, starting_combinations, validate_cards,
)


def test_all_cards_round_trip() -> None:
    cards = standard_cards()
    assert len(cards) == len(set(cards)) == 52
    assert {card.code for card in cards} == set(range(52))
    assert Counter(card.rank for card in cards) == {rank: 4 for rank in Rank}
    assert Counter(card.suit for card in cards) == {suit: 13 for suit in Suit}
    for rank in Rank:
        for suit in Suit:
            card = Card.from_parts(rank, suit)
            assert card.rank is rank and card.suit is suit
            assert Card.parse(str(card)) == card
            assert card.code == 4 * (int(rank) - 2) + int(suit)
    assert serialize_cards(cards) == ''.join(str(card) for card in cards)
    assert parse_cards(serialize_cards(cards)) == cards
    assert parse_cards(' As\tKh 2c\n') == parse_cards('AsKh2c')
    assert parse_cards('') == ()


@pytest.mark.parametrize('value', [-1, 52, 100, True, 1.0, '1', None])
def test_invalid_codes(value) -> None:
    with pytest.raises(ValueError):
        Card(value)


@pytest.mark.parametrize('text', ['', 'A', 'AS', 'as', '10s', '1s', 'Ax', '??',
                                  ' As', 'As ', '♠A', None, 42])
def test_invalid_tokens(text) -> None:
    with pytest.raises(ValueError):
        Card.parse(text)


@pytest.mark.parametrize('text', ['AsAs', 'As As', 'AsK', 'A s', 'As,Kh', '??', None])
def test_invalid_card_sequences(text) -> None:
    with pytest.raises(ValueError):
        parse_cards(text)


def test_values_are_immutable_and_typed() -> None:
    card = Card.parse('As')
    with pytest.raises(FrozenInstanceError):
        card.code = 0
    with pytest.raises(ValueError):
        Card.from_parts(14, Suit.SPADES)
    with pytest.raises(ValueError):
        Card.from_parts(Rank.ACE, 3)
    with pytest.raises(ValueError):
        validate_cards([card, 'Kh'])
    with pytest.raises(ValueError):
        serialize_cards([card, card])


def test_exact_starting_hand_partition() -> None:
    pairs = starting_combinations()
    assert len(pairs) == comb(52, 2) == 1326
    assert len({frozenset(pair) for pair in pairs}) == 1326
    classes = Counter(starting_class(pair) for pair in pairs)
    assert tuple(sorted(classes)) == starting_classes()
    assert len(classes) == 169
    assert len([name for name in classes if len(name) == 2]) == 13
    assert len([name for name in classes if name.endswith('s')]) == 78
    assert len([name for name in classes if name.endswith('o')]) == 78
    for name, count in classes.items():
        assert count == (6 if len(name) == 2 else 4 if name.endswith('s') else 12)
    for pair in pairs:
        assert starting_class(pair) == starting_class(reversed(pair))
    assert starting_class(parse_cards('KsAs')) == 'AKs'
    assert starting_class(parse_cards('AdKs')) == 'AKo'
    assert starting_class(parse_cards('AhAc')) == 'AA'


@pytest.mark.parametrize('text', ['', 'As', 'AsKhQd'])
def test_starting_class_requires_two(text: str) -> None:
    with pytest.raises(ValueError):
        starting_class(parse_cards(text))
