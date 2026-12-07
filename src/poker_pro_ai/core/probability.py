"""Exact finite-population probabilities; draw completion does not imply a win."""

from collections.abc import Iterable, Iterator
from fractions import Fraction
from itertools import combinations
from math import comb

from poker_pro_ai.core.cards import Card, validate_cards
from poker_pro_ai.core.deck import Deck


def nonnegative_integer(value: int, name: str) -> int:
    """Reject booleans, non-integers and negative counts."""
    if type(value) is not int or value < 0:
        raise ValueError(f"{name} must be a nonnegative integer")
    return value


def combinations_count(population: int, draws: int) -> int:
    """C(N,n), including zero for n>N; counts must be nonnegative integers."""
    nonnegative_integer(population, "population")
    nonnegative_integer(draws, "draws")
    return comb(population, draws) if draws <= population else 0


def hypergeometric(population: int, successes: int, draws: int, hits: int) -> Fraction:
    """P(X=k)=C(K,k)C(N-K,n-k)/C(N,n), sampling without replacement.

    Invalid population/draw configurations raise; impossible hit counts have mass 0.
    """
    for name, value in (("population", population), ("successes", successes),
                        ("draws", draws), ("hits", hits)):
        nonnegative_integer(value, name)
    if successes > population or draws > population:
        raise ValueError("Successes and draws must fit the population")
    if hits > draws or hits > successes or draws - hits > population - successes:
        return Fraction(0)
    return Fraction(comb(successes, hits) * comb(population-successes, draws-hits),
                    comb(population, draws))


def draw_completion(population: int, outs: int, draws: int, *, minimum_hits: int = 1) -> Fraction:
    """Probability of at least minimum_hits among specified distinct outs.

    Assumes every out remains a success and all unseen cards are equally likely.
    This is a draw-completion event, not showdown equity or a 'clean outs' claim.
    """
    nonnegative_integer(minimum_hits, "minimum_hits")
    # Validate even if the requested event is impossible.
    hypergeometric(population, outs, draws, 0)
    return sum((hypergeometric(population, outs, draws, k)
                for k in range(minimum_hits, min(draws, outs)+1)), Fraction(0))


def enumerate_runouts(known: Iterable[Card], draws: int, *, max_outcomes: int = 100000) -> Iterator[tuple[Card, ...]]:
    """Enumerate unordered runouts exactly, excluding known cards, with preflight budget.

    For terminal showdown, each unordered runout has the same number of orderings.
    No betting-street or ordered-path interpretation is provided.
    """
    cards = Deck(excluded=validate_cards(known)).remaining
    nonnegative_integer(draws, "draws")
    nonnegative_integer(max_outcomes, "max_outcomes")
    if draws > len(cards):
        raise ValueError("Not enough unseen cards")
    count = combinations_count(len(cards), draws)
    if count > max_outcomes:
        raise ValueError(f"Runout enumeration needs {count} outcomes; budget is {max_outcomes}")
    return combinations(cards, draws)


def specified_outs_probability(outs: Iterable[Card], known: Iterable[Card], draws: int,
                              *, minimum_hits: int = 1) -> Fraction:
    """Complete a specified physical-card event after excluding all known cards."""
    successes = validate_cards(outs)
    available = Deck(excluded=validate_cards(known)).remaining
    if not set(successes).issubset(available):
        raise ValueError("An out is already known and cannot be drawn")
    return draw_completion(len(available), len(successes), draws, minimum_hits=minimum_hits)
