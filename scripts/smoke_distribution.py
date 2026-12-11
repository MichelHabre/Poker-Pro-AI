"""Smoke-test an installed wheel from an isolated interpreter, without source paths.

Example: /tmp/clean-venv/bin/python -I scripts/smoke_distribution.py --expected-version 0.4.0a1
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


def settlement_smoke(evaluator: object = None) -> None:
    """Core-only fold ledger and actual optional evaluator showdown boundary."""
    from poker_pro_ai.core.settlement import construct_pots, settle
    from poker_pro_ai.core.settlement_integration import settle_betting
    from poker_pro_ai.core.settlement_types import Participant
    from poker_pro_ai.core.game_config import PlayerId, SeatId
    from poker_pro_ai.core.game_state import TerminalReason
    from poker_pro_ai.core.evaluation import HandEvaluator
    from typing import cast

    ps = tuple(Participant(PlayerId(f'p{i}'),SeatId(i),v+10,10,v)
               for i,v in enumerate((50,100,200)))
    assert [p.amount for p in construct_pots(ps).pots] == [150,100]
    root = initialize(GameConfig.heads_up(),Deck(seed=17).remaining)
    actor = root.snapshot.table.actor
    assert actor is not None
    terminal = apply_action(root,ActionRequest(actor,Action(ActionKind.FOLD),0)).state
    assert terminal is not None
    result = settle_betting(terminal)
    assert sum(e.final_stack for e in result.result.entries) == 400
    assert result == settle_betting(terminal)
    assert result.result.observation().exposed == ()
    if evaluator is not None:
        board = parse_cards('AsKsQsJsTs')
        remaining = tuple(c for c in standard_cards() if c not in board)
        holes = tuple(PrivatePlayerState(p.player,remaining[2*i:2*i+2]) for i,p in enumerate(ps))
        final = settle(ps,SeatId(0),TerminalReason.SHOWDOWN,board,holes,cast(HandEvaluator,evaluator))
        assert sum(e.final_stack for e in final.entries) == 380
        assert final.exposed


def full_hand_smoke(evaluator: object = None) -> None:
    """Installed full-hand fold/replay without dependencies; actual checkdown if supplied."""
    from typing import cast
    from poker_pro_ai.core.evaluation import HandEvaluator
    from poker_pro_ai.core.hand_engine import HandEngine, binding
    from poker_pro_ai.core.hand_replay import dump_private_replay, load_private_replay, dump_public
    from poker_pro_ai.core.hand_types import HandId, HandRequest, EvaluatorIdentity, ReplayMetadata

    identity = EvaluatorIdentity('installed-smoke-port','1',dependencies=(
        (('pokerkit',distribution('pokerkit').version),) if evaluator is not None else ()))
    engine = HandEngine(cast(HandEvaluator,evaluator) if evaluator is not None else ConstantEvaluator(),identity)
    meta = ReplayMetadata(identity,'installed-wheel-'+distribution('poker-pro-ai').version,'isolated-Python',17)
    root = engine.start(HandId('wheel','fold'),GameConfig.heads_up(),Deck(seed=17).remaining,meta).state
    assert root is not None
    actor = root.betting.snapshot.table.actor
    assert actor is not None
    final = engine.act(root,HandRequest(binding(root),actor,Action(ActionKind.FOLD))).state
    assert final is not None and final.settlement is not None
    assert sum(e.final_stack for e in final.settlement.entries) == 400
    serialized = dump_private_replay(engine,final).text
    assert serialized is not None
    assert load_private_replay(engine,serialized).states[-1] == final
    public = dump_public(engine,final).text
    assert public is not None and 'initial_deck' not in public and 'metadata' not in public
    from poker_pro_ai.core.trusted_hand import TrustedHandEngine
    from poker_pro_ai.core.information_set import decision_information
    trusted = TrustedHandEngine(engine.evaluator,identity)
    owned = trusted.start(root.hand,root.config,root.initial_deck,root.metadata).state
    assert owned is not None
    selected = trusted.observe(owned,actor).observation
    assert selected is not None and decision_information(selected).acting_seat == 0
    owned_final = trusted.act(owned,HandRequest(binding(root),actor,Action(ActionKind.FOLD))).state
    assert owned_final is not None and owned_final.snapshot == final
    verified = trusted.load_replay(serialized).state
    assert verified is not None and verified.snapshot == final
    if evaluator is not None:
        state = root
        while state.settlement is None:
            actor = state.betting.snapshot.table.actor
            assert actor is not None
            view = engine.observe(state,actor).observation
            assert view is not None
            choice = next(d for d in view.legal if d.kind in (ActionKind.CALL,ActionKind.CHECK))
            updated = engine.act(state,HandRequest(binding(state),actor,Action(choice.kind,choice.minimum))).state
            assert updated is not None
            state = updated
        assert len(state.betting.snapshot.deck_order) == 40 and len(state.commands) == 8
        text = dump_private_replay(engine,state).text
        assert text is not None and load_private_replay(engine,text).states[-1] == state
        verified_actual = trusted.load_replay(text).state
        assert verified_actual is not None and verified_actual.snapshot == state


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
    from poker_pro_ai.research.kuhn_validation import validate_kuhn
    assert validate_kuhn()['history_nodes'] == 55
    from poker_pro_ai.research.kuhn_strategy_validation import validate_strategies
    assert validate_strategies()['individual_policy_values_checked'] == 640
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
    settlement_smoke()
    full_hand_smoke()
    if args.evaluation:
        from poker_pro_ai.adapters.pokerkit_evaluator import PokerKitEvaluator

        assert distribution('pokerkit').version == '0.7.8'
        settlement_smoke(PokerKitEvaluator())
        full_hand_smoke(PokerKitEvaluator())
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
