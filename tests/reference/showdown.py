"""Small-state oracle: direct cartesian holdings and rank-classifier enumeration.

No production equity, joint planner, probability helpers, sampler or accumulator.
Shares use independently implemented rank/suit classification, not PokerKit.
"""

from fractions import Fraction
from itertools import combinations, product

from poker_pro_ai.core.cards import standard_cards
from tests.reference.high_poker import seven


def reference_equity(scenario):
    known=set(scenario.hero+scenario.board+scenario.dead)
    candidates=[]
    for opponent in scenario.opponents:
        if opponent is None:
            candidates.append([(pair,Fraction(1)) for pair in combinations(standard_cards(),2)])
        else:
            candidates.append([(entry.cards,entry.weight) for entry in opponent.entries])
    mass=Fraction(0)
    events=[Fraction(0)]*3
    shares=[Fraction(0)]*(len(candidates)+1)
    count=0
    for joint in product(*candidates):
        holes=tuple(card for hand,_ in joint for card in hand)
        if len(set(holes))!=len(holes) or known.intersection(holes): continue
        weight=Fraction(1)
        for _,value in joint: weight*=value
        remaining=[c for c in standard_cards() if c not in known and c not in holes]
        for runout in combinations(remaining,5-len(scenario.board)):
            board=scenario.board+runout
            values=[seven(scenario.hero+board)]+[seven(hand+board) for hand,_ in joint]
            winners=[i for i,value in enumerate(values) if value==max(values)]
            mass+=weight
            count+=1
            events[0 if winners==[0] else 1 if 0 in winners else 2]+=weight
            for winner in winners: shares[winner]+=weight/Fraction(len(winners))
    return tuple(v/mass for v in events),tuple(v/mass for v in shares),count
