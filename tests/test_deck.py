"""No-replacement draws, known cards, local randomness and atomic failure."""

import random
from random import Random

import pytest

from poker_pro_ai.core.cards import Card, parse_cards, standard_cards
from poker_pro_ai.core.deck import Deck


def test_standard_deck_and_exclusion() -> None:
    known = parse_cards('AsKh')
    deck = Deck(excluded=iter(known))
    assert deck.remaining == tuple(c for c in standard_cards() if c not in known)
    assert len(deck) == 50
    drawn = deck.draw(50)
    assert len(set(drawn)) == 50
    assert not set(drawn) & set(known)
    assert len(deck) == 0
    assert deck.draw(0) == ()
    with pytest.raises(ValueError):
        deck.draw()
    assert Deck(excluded=standard_cards()).remaining == ()


def test_draw_remove_and_failure_are_atomic() -> None:
    deck = Deck()
    assert deck.draw() == (Card(0),)
    deck.remove([Card(1), Card(5)])
    before = deck.remaining
    for cards in [[Card(1)], [Card(2), Card(0)], [Card(2), Card(2)], ['As']]:
        with pytest.raises(ValueError):
            deck.remove(cards)
        assert deck.remaining == before
    assert deck.draw(2) == (Card(2), Card(3))
    assert Card(5) not in deck.remaining


@pytest.mark.parametrize('count', [-1, 53, True, 1.5, '2', None])
def test_invalid_draws(count) -> None:
    deck = Deck()
    before = deck.remaining
    with pytest.raises(ValueError):
        deck.draw(count)
    assert deck.remaining == before


@pytest.mark.parametrize('seed', [True, '1', 1.2])
def test_invalid_seeds(seed) -> None:
    with pytest.raises(ValueError):
        Deck(seed=seed)


def test_duplicate_exclusion_and_invalid_rng() -> None:
    with pytest.raises(ValueError):
        Deck(excluded=[Card(0), Card(0)])
    with pytest.raises(ValueError):
        Deck().shuffle(None)


def test_reproducibility_and_global_rng_isolation() -> None:
    before = random.getstate()
    first = Deck(seed=20261207, excluded=parse_cards('As'))
    second = Deck(seed=20261207, excluded=parse_cards('As'))
    assert first.remaining == second.remaining
    assert first.remaining != Deck(seed=20261208, excluded=parse_cards('As')).remaining
    assert set(first.remaining) == set(standard_cards()) - {Card.parse('As')}
    assert first.draw(10) == second.draw(10)
    first.shuffle(Random(17))
    second.shuffle(Random(17))
    assert first.remaining == second.remaining
    assert random.getstate() == before
