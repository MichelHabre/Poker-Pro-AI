"""Original direct wager-ledger oracle; no production evaluation imports.

Fixtures specify aggressive-action probability in J,Q,K order: P0 opening bet,
P0 call after check-bet, P1 bet after check, P1 call against opening bet.
Enumeration includes off-path choices: six binary information sets ->64 policies.
"""

from fractions import Fraction
from itertools import product
from typing import TypeAlias

from poker_pro_ai.research.kuhn_reference import reference_tree

Triple: TypeAlias = tuple[Fraction, Fraction, Fraction]
Fixture: TypeAlias = tuple[Triple, Triple, Triple, Triple]
PurePolicy: TypeAlias = tuple[int, ...]


def equilibrium(a: Fraction) -> Fixture:
    """Independently specified equilibrium family, not a solved strategy."""
    if type(a) is not Fraction or not 0 <= a <= Fraction(1, 3):
        raise ValueError('invalid equilibrium parameter')
    return ((a, Fraction(), 3*a), (Fraction(), a+Fraction(1, 3), Fraction(1)),
            (Fraction(1, 3), Fraction(), Fraction(1)),
            (Fraction(), Fraction(1, 3), Fraction(1)))


UNIFORM: Fixture = ((Fraction(1, 2),) * 3,) * 4
ASYMMETRIC: Fixture = (
    (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)),
    (Fraction(), Fraction(2, 3), Fraction(1)),
    (Fraction(1, 5), Fraction(2, 5), Fraction(4, 5)),
    (Fraction(1, 3), Fraction(1, 2), Fraction(5, 6)),
)


def ledger_utility(fixture: Fixture, responder: int | None = None,
                   policy: PurePolicy = ()) -> tuple[Fraction, Fraction]:
    """Sum six deals/five legal endings directly using independent ledger payoffs.

    Pure bits0..2 choose opening bet/after-check bet; bits3..5 choose
    check-bet call/opening-bet call. No production key parser or reach helper.
    """
    if responder is not None and (responder not in (0, 1) or len(policy) != 6
                                  or any(bit not in (0, 1) for bit in policy)):
        raise ValueError('invalid pure response')
    table = reference_tree()
    ranks = 'JQK'
    total = Fraction()
    for x in ranks:
        for y in ranks:
            if x == y:
                continue
            b0 = fixture[0][ranks.index(x)]
            c0 = fixture[1][ranks.index(x)]
            b1 = fixture[2][ranks.index(y)]
            c1 = fixture[3][ranks.index(y)]
            if responder == 0:
                b0, c0 = Fraction(policy[ranks.index(x)]), Fraction(policy[3+ranks.index(x)])
            if responder == 1:
                b1, c1 = Fraction(policy[ranks.index(y)]), Fraction(policy[3+ranks.index(y)])
            paths = (
                (('check', 'check'), (1-b0)*(1-b1)),
                (('check', 'bet', 'call'), (1-b0)*b1*c0),
                (('check', 'bet', 'fold'), (1-b0)*b1*(1-c0)),
                (('bet', 'call'), b0*c1),
                (('bet', 'fold'), b0*(1-c1)),
            )
            if sum((mass for _, mass in paths), Fraction()) != 1:
                raise ValueError('reference terminal mass')
            for line, mass in paths:
                total += mass * table[(x+y,) + line].utilities[0] / 6
    return total, -total


def enumerate_responses(fixture: Fixture, player: int) -> tuple[tuple[PurePolicy, Fraction], ...]:
    """Evaluate all64 deterministic selected policies, with no production calls."""
    if type(player) is not int or player not in (0, 1):
        raise ValueError('invalid player')
    return tuple((bits, ledger_utility(fixture, player, bits)[player])
                 for bits in product((0, 1), repeat=6))
