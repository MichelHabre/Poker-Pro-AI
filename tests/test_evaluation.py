"""Hand-worked fixtures plus independent sampled seven-card validation."""

from itertools import permutations
from random import Random

import pytest
from pokerkit import StandardHighHand

from poker_pro_ai.adapters.pokerkit_evaluator import PokerKitEvaluator
from poker_pro_ai.core.cards import Card, parse_cards, serialize_cards, standard_cards
from poker_pro_ai.core.evaluation import HandEvaluator
from tests.reference.high_poker import five, seven

EVALUATOR: HandEvaluator = PokerKitEvaluator()

# Category codes and complete comparison keys are hand-established here.
CASES = [
    ('AsKd9c5h3s', 0, (14,13,9,5,3)),
    ('AsAdKcQhJs', 1, (14,13,12,11)),
    ('AsAdKcKhJs', 2, (14,13,11)),
    ('AsAdAcKhJs', 3, (14,13,11)),
    ('As2d3c4h5s', 4, (5,)),
    ('TsJdQcKhAs', 4, (14,)),
    ('AsJs9s5s3s', 5, (14,11,9,5,3)),
    ('AsAdAcKhKs', 6, (14,13)),
    ('AsAdAcAhKs', 7, (14,13)),
    ('As2s3s4s5s', 8, (5,)),
    ('TsJsQsKsAs', 8, (14,)),
    ('AsAdAcKsKdKc2h', 6, (14,13)),  # two trips
    ('AsAdKsKdQsQd2h', 2, (14,13,12)),  # three pairs
    ('AsAdAcAhKsKd2h', 7, (14,13)),
    ('AsJs9s7s5s3s2h', 5, (14,11,9,7,5)),  # six-card flush
    ('AsKsQsJsTs9s8s', 8, (14,)),
    ('As2d3c4h5s6d7c', 4, (7,)),  # multiple straights
    ('AsAdAcKsKdQhQs', 6, (14,13)),  # multiple full houses
    ('2c3d4h5s6c7d8h', 4, (8,)),
]


@pytest.mark.parametrize('text,category,kickers', CASES)
def test_hand_worked_values(text, category, kickers) -> None:
    cards = parse_cards(text)
    result = EVALUATOR.evaluate(cards)
    assert (result.value.category, result.value.kickers) == (category, kickers)
    assert len(set(result.best_five)) == 5
    assert set(result.best_five).issubset(cards)
    assert five(result.best_five) == (category, kickers)


@pytest.mark.parametrize('stronger,weaker', [
    ('AsAdKhQdJs','AsAdKhQdTs'),  # last pair kicker
    ('AsAdKhQdJs','AsAdKhJdTs'),  # second kicker
    ('AsAdKhQdJs','AsAdQhJdTs'),  # first kicker
    ('KsKdAhQdJs','QsQdAhKdJs'),  # pair rank dominates
    ('AsAdKsKd2h','AsAdQsQdKh'),
    ('AsAdKsKdQh','AsAdKsKdJh'),
    ('AsAdAcKhQs','AsAdAcKhJs'),
    ('AsAdAcKhQs','AsAdAcQhJs'),
    ('KsKdKc2h2s','QsQdQcAhAs'),  # trips dominate full house
    ('AsAdAcKhKs','AsAdAcQhQs'),
    ('2c2d2h2sAs','2c2d2h2sKs'),
    ('6c5d4h3s2c','As2d3h4s5c'),
    ('AsKsQsJsTs','KsQsJsTs9s'),
    ('AsJs9s5s3s','AsJs9s5s2s'),
    ('AsKd9c5h3s','AsKd9c5h2s'),
])
def test_kickers_and_rank_comparisons(stronger, weaker) -> None:
    assert EVALUATOR.evaluate(parse_cards(stronger)).value > EVALUATOR.evaluate(parse_cards(weaker)).value


def test_category_order() -> None:
    values = [EVALUATOR.evaluate(parse_cards(CASES[i][0])).value
              for i in [0,1,2,3,4,6,7,8,9]]
    assert values == sorted(values)
    assert len(set(values)) == 9


def test_ties_and_board_plays() -> None:
    assert EVALUATOR.evaluate(parse_cards('AsAdKhQcJs')).value == EVALUATOR.evaluate(parse_cards('AcAhKdQsJc')).value
    board = parse_cards('AsKsQsJsTs')
    assert EVALUATOR.evaluate(board + parse_cards('2c3d')).value == EVALUATOR.evaluate(board + parse_cards('AhAd')).value
    # Selecting physical representatives must not depend on input order.
    cards = parse_cards('AsAdAcKsKdKh2c')
    expected = EVALUATOR.evaluate(cards)
    for perm in list(permutations(cards))[:100]:
        assert EVALUATOR.evaluate(perm) == expected
    assert EVALUATOR.evaluate(reversed(cards)) == expected


@pytest.mark.parametrize('size', [0,1,2,3,4,6,8,9,52])
def test_invalid_hand_lengths(size) -> None:
    with pytest.raises(ValueError):
        EVALUATOR.evaluate(standard_cards()[:size])


def test_duplicate_and_noncard_rejection() -> None:
    with pytest.raises(ValueError):
        EVALUATOR.evaluate([Card(0)] * 5)
    with pytest.raises(ValueError):
        EVALUATOR.evaluate(['As'] * 5)
    with pytest.raises(ValueError):
        EVALUATOR.evaluate(standard_cards()[:6] + (Card(0),))


def test_independent_seven_card_reference() -> None:
    rng = Random(20261207)
    deck = standard_cards()
    for _ in range(10000):
        cards = tuple(rng.sample(deck, 7))
        result = EVALUATOR.evaluate(cards)
        expected = seven(cards)
        assert (result.value.category, result.value.kickers) == expected
        assert five(result.best_five) == expected
        # Cyclic suit relabeling preserves rank, independent of suit encoding.
        relabeled = tuple(Card(4*(int(c.rank)-2)+(int(c.suit)+1)%4) for c in cards)
        assert EVALUATOR.evaluate(relabeled).value == result.value


def test_comparison_key_matches_pokerkit_order() -> None:
    rng = Random(71)
    deck = standard_cards()
    for _ in range(1000):
        a, b = (tuple(rng.sample(deck, 5)) for _ in range(2))
        x, y = EVALUATOR.evaluate(a).value, EVALUATOR.evaluate(b).value
        pk_x, pk_y = StandardHighHand(serialize_cards(a)), StandardHighHand(serialize_cards(b))
        assert (x > y) == (pk_x > pk_y)
        assert (x == y) == (pk_x == pk_y)
