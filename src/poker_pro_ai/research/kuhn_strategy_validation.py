"""Bounded exact cross-check of generic evaluation against all pure Kuhn policies."""

from fractions import Fraction
from typing import Any

from poker_pro_ai.core.extensive_game import TraversalBudget, TraversalBudgetError
from poker_pro_ai.core.strategy_evaluation import (
    BehavioralProfile, evaluate_profile, profile_metrics,
)
from poker_pro_ai.research.kuhn import KuhnGame
from poker_pro_ai.research.kuhn_profiles import kuhn_profile, reference_bits
from poker_pro_ai.research.kuhn_strategy_reference import (
    ASYMMETRIC, UNIFORM, enumerate_responses, equilibrium, ledger_utility,
)


def validate_strategies() -> dict[str, Any]:
    """Validate five profiles/ten exhaustive maxima/640 individual root values.

    Pure-policy construction is explicit here; independent oracle uses its separate
    direct ledger, no production helpers. Every failure aborts the exact result.
    """
    game = KuhnGame()
    fixtures = [('equilibrium0', equilibrium(Fraction())),
                ('equilibrium1_6', equilibrium(Fraction(1, 6))),
                ('equilibrium1_3', equilibrium(Fraction(1, 3))),
                ('uniform', UNIFORM), ('asymmetric', ASYMMETRIC)]
    results: list[dict[str, Any]] = []
    checked = 0
    for name, fixture in fixtures:
        profile = kuhn_profile(fixture)
        metrics = profile_metrics(game, profile)
        if metrics.utilities != ledger_utility(fixture):
            raise ValueError('independent profile utility mismatch')
        for player, response in enumerate(metrics.responses):
            enumeration = enumerate_responses(fixture, player)
            if (len(enumeration) != 64
                    or response.utility != max(value for _, value in enumeration)
                    or response.utility != ledger_utility(fixture, player,
                                                          reference_bits(response))[player]):
                raise ValueError('independent best response mismatch')
            for bits, expected in enumeration:
                entries = []
                for key, dist in profile.entries:
                    actor, rank, public = key.split(':')
                    if int(actor) != player:
                        entries.append((key, dist))
                        continue
                    slot = 'JQK'.index(rank) + (3 if public in ('bet', 'check,bet') else 0)
                    aggressive = 'call' if public in ('bet', 'check,bet') else 'bet'
                    chosen = (aggressive if bits[slot] else
                              next(a for a, _ in dist if a != aggressive))
                    entries.append((key, tuple((a, Fraction(int(a == chosen))) for a, _ in dist)))
                pure = BehavioralProfile(game, entries)
                if evaluate_profile(game, pure).utilities[player] != expected:
                    raise ValueError('individual pure policy utility mismatch')
                checked += 1
        results.append({'fixture': name, 'utilities': list(map(str, metrics.utilities)),
                        'best_response_utilities': [str(r.utility) for r in metrics.responses],
                        'gains': list(map(str, metrics.gains)),
                        'nash_conv': str(metrics.nash_conv),
                        'exploitability': str(metrics.exploitability)})
    rejected = []
    profile = kuhn_profile(UNIFORM)
    for label, budget in [('histories54', TraversalBudget(54)),
                          ('depth3', TraversalBudget(256, 3)),
                          ('edges5', TraversalBudget(256, 8, 5))]:
        try:
            profile_metrics(game, profile, budget)
        except TraversalBudgetError:
            rejected.append(label)
        else:
            raise ValueError('budget not enforced')
    return {'fixtures': results, 'fixture_count': 5, 'pure_policies_per_player': 64,
            'individual_policy_values_checked': checked, 'exhaustive_maxima_checked': 10,
            'returned_policies_independently_checked': 10,
            'budget_rejections': rejected, 'failed_cases': []}
