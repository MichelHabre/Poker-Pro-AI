"""PokerKit high-hand adapter; no third-party types cross the core port."""

from collections import Counter
from collections.abc import Iterable

from pokerkit import Card as PKCard
from pokerkit import Label, Rank as PKRank, StandardHighHand, Suit as PKSuit

from poker_pro_ai.core.cards import Card, standard_cards, validate_cards
from poker_pro_ai.core.evaluation import EvaluatedHand, HandCategory, HandValue

# Pre-convert the bounded card universe once; no per-evaluation string parsing.
_PK_CARDS = tuple(PKCard(PKRank(str(card)[0]), PKSuit(str(card)[1]))
                  for card in standard_cards())
_FROM_PK = {card: Card(code) for code, card in enumerate(_PK_CARDS)}
_CATEGORIES = {
    Label.HIGH_CARD: HandCategory.HIGH_CARD,
    Label.ONE_PAIR: HandCategory.ONE_PAIR,
    Label.TWO_PAIR: HandCategory.TWO_PAIR,
    Label.THREE_OF_A_KIND: HandCategory.THREE_OF_A_KIND,
    Label.STRAIGHT: HandCategory.STRAIGHT,
    Label.FLUSH: HandCategory.FLUSH,
    Label.FULL_HOUSE: HandCategory.FULL_HOUSE,
    Label.FOUR_OF_A_KIND: HandCategory.FOUR_OF_A_KIND,
    Label.STRAIGHT_FLUSH: HandCategory.STRAIGHT_FLUSH,
}


class PokerKitEvaluator:
    """Evaluate 5/7 known cards using pinned PokerKit's StandardHighHand lookup."""

    def evaluate(self, cards: Iterable[Card]) -> EvaluatedHand:
        """Validate before evaluation; return deterministic best-five and neutral key."""
        hand = tuple(sorted(validate_cards(cards)))
        if len(hand) not in (5, 7):
            raise ValueError("Evaluation requires exactly five or seven cards")
        converted = tuple(_PK_CARDS[card.code] for card in hand)
        result = (StandardHighHand(converted) if len(hand) == 5
                  else StandardHighHand.from_game(converted))
        best = tuple(sorted(_FROM_PK[card] for card in result.cards))
        category = _CATEGORIES[result.entry.label]
        ranks = [int(card.rank) for card in best]
        kickers: tuple[int, ...]
        if category in (HandCategory.STRAIGHT, HandCategory.STRAIGHT_FLUSH):
            kickers = (5 if set(ranks) == {14, 2, 3, 4, 5} else max(ranks),)
        else:
            # Decode PP's stable rank key from the library-selected five cards.
            # Multiplicity first yields quads/trips/pairs before their kickers.
            counts = Counter(ranks)
            kickers = tuple(sorted(counts, key=lambda rank: (counts[rank], rank),
                                   reverse=True))
        return EvaluatedHand(HandValue(category, kickers), best)
