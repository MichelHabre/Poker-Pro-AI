"""Exact five-card validation; run with python -m pytest -m slow -s."""

from collections import Counter
from itertools import combinations
from math import comb
from time import perf_counter

import pytest
from pokerkit import StandardHighHand

from poker_pro_ai.adapters.pokerkit_evaluator import PokerKitEvaluator
from poker_pro_ai.core.cards import standard_cards, serialize_cards
from tests.reference.high_poker import five

EXPECTED = {8:40, 7:624, 6:3744, 5:5108, 4:10200, 3:54912,
            2:123552, 1:1098240, 0:1302540}


def test_distribution_derivation() -> None:
    """Independent counting formulas; categories are disjoint, royal included in SF."""
    derived = {
        8: 10*4,
        7: 13*48,
        6: 13*comb(4,3)*12*comb(4,2),
        5: (comb(13,5)-10)*4,
        4: 10*(4**5-4),
        3: 13*comb(4,3)*comb(12,2)*4**2,
        2: comb(13,2)*comb(4,2)**2*11*4,
        1: 13*comb(4,2)*comb(12,3)*4**3,
        0: (comb(13,5)-10)*(4**5-4),
    }
    assert derived == EXPECTED
    assert sum(derived.values()) == comb(52,5) == 2598960


@pytest.mark.slow
def test_exhaustive_five_card_distribution() -> None:
    evaluator = PokerKitEvaluator()
    counts = Counter()
    distinct = {}
    start = perf_counter()
    for i, cards in enumerate(combinations(standard_cards(),5),1):
        value = evaluator.evaluate(cards).value
        key = (int(value.category), value.kickers)
        assert key == five(cards), cards
        counts[int(value.category)] += 1
        if key not in distinct:
            distinct[key] = cards
        if i % 500000 == 0:
            print(f'Validated {i:,} hands in {perf_counter()-start:.2f}s', flush=True)
    assert counts == EXPECTED
    assert sum(counts.values()) == 2598960
    assert len(distinct) == 7462
    # Distribution equality alone cannot prove ordering. Verify that every distinct
    # independently established rank key has the same total order in PokerKit.
    indices = [StandardHighHand(serialize_cards(distinct[key])).entry.index
               for key in sorted(distinct)]
    assert len(set(indices)) == 7462
    assert indices == sorted(indices)
    print(f'Exhaustive counts={dict(sorted(counts.items()))}; distinct values={len(distinct)}; seconds={perf_counter()-start:.6f}',flush=True)
