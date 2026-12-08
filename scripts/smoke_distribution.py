"""Smoke-test an installed wheel from an isolated interpreter, without source paths.

Example: /tmp/clean-venv/bin/python -I scripts/smoke_distribution.py --expected-version 0.3.0a2
Add --evaluation after installing the optional evaluation extra. No test dependency.
"""

import argparse
from collections.abc import Iterable
from fractions import Fraction
from importlib import import_module
from importlib.metadata import distribution
from importlib.util import find_spec
from pathlib import Path
import sys

from poker_pro_ai.core.cards import Card, parse_cards
from poker_pro_ai.core.deck import Deck
from poker_pro_ai.core.decision_math import TerminalCall
from poker_pro_ai.core.equity import EquityEngine, EquityScenario
from poker_pro_ai.core.equity_value import value_equity
from poker_pro_ai.core.evaluation import EvaluatedHand, HandCategory, HandValue
from poker_pro_ai.core.expected_value import ChipDistribution
from poker_pro_ai.core.probability import combinations_count
from poker_pro_ai.core.ranges import WeightedRange
from poker_pro_ai.core.game_config import GameConfig
from poker_pro_ai.core.game_actions import Action, ActionKind, ActionRequest
from poker_pro_ai.core.betting import initialize, legal_actions, apply_action, observe_betting
from poker_pro_ai.core.game_state import Phase, PlayerState, PrivatePlayerState, SimulatorState, TableState, observe
from poker_pro_ai.core.cards import standard_cards


class ConstantEvaluator:
    """Core-only port exercise; this is deliberately not a real hand evaluator."""

    def evaluate(self, cards: Iterable[Card]) -> EvaluatedHand:
        return EvaluatedHand(HandValue(HandCategory.HIGH_CARD, (14,)), tuple(cards)[:5])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--expected-version', required=True)
    parser.add_argument('--evaluation', action='store_true')
    args = parser.parse_args()
    package = distribution('poker-pro-ai')
    assert package.version == args.expected_version
    assert package.metadata['Requires-Python'] == '>=3.11'
    assert 'License-Expression' not in package.metadata  # No project license selected.
    assert all('extra ==' in req for req in package.requires or [])
    package_file = import_module('poker_pro_ai').__file__
    assert package_file is not None
    location = Path(package_file).resolve().parent
    assert location.is_relative_to(Path(sys.prefix).resolve()), location
    assert (location/'py.typed').is_file()
    assert combinations_count(52, 2) == 1326
    assert len(Deck(seed=20261207)) == 52
    assert ChipDistribution([(-50, Fraction(1, 2)), (0, Fraction(1, 4)),
                             (150, Fraction(1, 4))]).mean == Fraction(25, 2)
    scenario = EquityScenario(parse_cards('AsAd'), (WeightedRange.known(parse_cards('KhKd')),),
                              parse_cards('2c3d7h9sTc'))
    source = EquityEngine(ConstantEvaluator()).exact(scenario)
    assert source.equity == Fraction(1, 2)
    assert value_equity(source, TerminalCall(150, 50).equity_model).net_value == 50
    config = GameConfig.heads_up()
    players = tuple(PlayerState(s.player, s.seat, 198, 2, 2) for s in config.seats)
    cards = standard_cards()
    private = tuple(PrivatePlayerState(s.player, cards[2*i:2*i+2]) for i, s in enumerate(config.seats))
    state = SimulatorState(TableState(config, players, Phase.PREFLOP), private, cards[4:])
    observation = observe(state, players[0].player)
    assert observation.own == private[0] and not observation.public.revealed_hands
    assert not hasattr(observation, 'deck_order')
    assert Action(ActionKind.RAISE, 6).amount == 6
    betting = initialize(config, Deck(seed=17).remaining)
    assert len(legal_actions(betting)) == 3
    actor = betting.snapshot.table.actor
    assert actor is not None
    transition = apply_action(betting, ActionRequest(actor, Action(ActionKind.FOLD), 0))
    assert transition.state is not None and transition.state.info.complete
    assert transition.state.snapshot.table.escrow == 2
    assert observe_betting(transition.state, actor).schema_version == 2
    if args.evaluation:
        from poker_pro_ai.adapters.pokerkit_evaluator import PokerKitEvaluator

        assert distribution('pokerkit').version == '0.7.8'
        actual = EquityEngine(PokerKitEvaluator()).exact(scenario)
        assert actual.equity == 1
        assert value_equity(actual, TerminalCall(150, 50).equity_model).net_value == 150
    else:
        assert find_spec('pokerkit') is None
        try:
            import_module('poker_pro_ai.adapters.pokerkit_evaluator')
        except ModuleNotFoundError as exc:
            assert exc.name == 'pokerkit'
        else:
            raise AssertionError('Optional adapter unexpectedly imported without PokerKit')
    print(f'Wheel smoke passed: version={package.version}, evaluation={args.evaluation}, package={location}')


if __name__ == '__main__':
    main()
