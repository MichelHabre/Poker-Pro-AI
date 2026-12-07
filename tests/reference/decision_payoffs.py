"""Test-only event settlement and equally likely ticket reference.

No production EV/model/math imports. Terminal payouts are accounted for by the
receipt of a pot share minus *new* spending; committed chips are never deducted.
"""

from fractions import Fraction
from statistics import mean, pvariance


def ticket_moments(outcomes: tuple[int, ...]) -> tuple[Fraction, Fraction]:
    values = tuple(Fraction(x) for x in outcomes)
    return mean(values), pvariance(values)


def call_tickets(pot: int, cost: int, winners: tuple[int, ...]) -> Fraction:
    """One equally likely ticket per showdown: 0 means lost, k means k-way hero tie."""
    cashflows = []
    for k in winners:
        wallet = Fraction(-cost)
        if k:
            wallet += Fraction(pot+cost, k)
        cashflows.append(wallet)
    return mean(cashflows)


def bet_tickets(pot: int, bet: int, fold_tickets: int, call_winners: tuple[int, ...]) -> Fraction:
    """Each fold is a pot receipt with our uncalled new bet refunded in full."""
    wallets = [Fraction(pot) for _ in range(fold_tickets)]
    for k in call_winners:
        wallet = Fraction(-bet)
        if k:
            wallet += Fraction(pot+bet+bet, k)
        wallets.append(wallet)
    return mean(wallets)
