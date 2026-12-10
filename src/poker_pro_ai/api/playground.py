"""Bounded browser-local protocol, outside the unchanged authoritative core.

Never pass FullHand/replay/handles to the selected JSON encoder. No network or I/O.
The caller owns the local runtime; this is not hostile-code isolation.
"""
from dataclasses import fields, is_dataclass
from enum import Enum
from fractions import Fraction
from importlib.metadata import version
import json
from random import Random
from typing import Any

from poker_pro_ai.adapters.scripted_player import DEMO_NAMES, scripted_action
from poker_pro_ai.core.cards import Card, parse_cards
from poker_pro_ai.core.deck import Deck
from poker_pro_ai.core.decision_math import TerminalCall
from poker_pro_ai.core.equity import EquityEngine, EquityScenario, EnumerationBudget, EnumerationBudgetExceeded, SamplingExhausted
from poker_pro_ai.core.equity_value import value_equity
from poker_pro_ai.core.game_actions import Action, ActionKind
from poker_pro_ai.core.game_config import GameConfig, PlayerId, SeatConfig, SeatId
from poker_pro_ai.core.hand_engine import HandEngine, binding
from poker_pro_ai.core.hand_replay import ReplayRecord, dump_private_replay, load_private_replay
from poker_pro_ai.core.hand_types import EvaluationRecord, EvaluatorIdentity, FullHand, HandId, HandRequest, ReplayMetadata
from poker_pro_ai.core.information_set import decision_information
from poker_pro_ai.core.probability import specified_outs_probability
from poker_pro_ai.core.ranges import WeightedRange
from poker_pro_ai.core.trusted_hand import TrustedHand, TrustedHandEngine


def selected(value: object) -> Any:
    """Encode ONLY selected public/own contracts, never privileged envelopes."""
    if isinstance(value, (FullHand, TrustedHand, ReplayRecord, ReplayMetadata, EvaluationRecord)):
        raise ValueError('Privileged envelope is not a selected value')
    if value is None or type(value) in (str, bool, int, float):
        return value
    if isinstance(value, Card):
        return str(value)
    if isinstance(value, Fraction):
        return str(value)
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, (tuple, list)):
        return [selected(x) for x in value]
    if is_dataclass(value) and not isinstance(value, type):
        return {f.name: selected(getattr(value, f.name)) for f in fields(value)}
    raise ValueError('Unsupported selected value')


def number(value: object, low: int = 0, high: int = 10000) -> int:
    if type(value) is not int or not low <= value <= high:
        raise ValueError('Invalid bounded integer')
    return value


def exact_keys(data: dict[str, Any], allowed: set[str], required: set[str] | None = None) -> None:
    if not set(data) <= allowed or (required is not None and not required <= set(data)):
        raise ValueError('Unexpected fields')


class Playground:
    """One session/hand, bounded replay, monotonic IDs, private demo RNG ownership."""

    def __init__(self, session: str) -> None:
        if not isinstance(session, str) or not session or len(session) > 64 or not session.isascii() or not session.isprintable():
            raise ValueError('Invalid session')
        from poker_pro_ai.adapters.pokerkit_evaluator import PokerKitEvaluator
        self.session = session
        self.last_id = 0
        self.counter = 0
        self.identity = EvaluatorIdentity('PP-PokerKitEvaluator', '1', dependencies=(('pokerkit', version('pokerkit')),))
        self.evaluator = PokerKitEvaluator()
        self.engine = TrustedHandEngine(self.evaluator, self.identity)
        self.reference = HandEngine(self.evaluator, self.identity)
        self.handle: TrustedHand | None = None
        self.history: tuple[FullHand, ...] = ()
        self.index = 0
        self.mode = 'play'
        self.demo = 'check-call'
        self.rng = Random(0)

    def request(self, value: object) -> dict[str, Any]:
        """Strict envelope and fixed failure records; no exception/input echo."""
        request_id: int | None = None
        try:
            if type(value) is not dict:
                raise ValueError('Expected object')
            exact_keys(value, {'v', 'session', 'id', 'op', 'payload'}, {'v', 'session', 'id', 'op', 'payload'})
            request_id = number(value['id'], 1, 2**31-1)
            if type(value['v']) is not int or value['v'] != 1 or value['session'] != self.session:
                return self._error(request_id, 'session')
            if request_id <= self.last_id:
                return self._error(request_id, 'stale')
            self.last_id = request_id
            if type(value['payload']) is not dict or type(value['op']) is not str:
                raise ValueError('Invalid payload')
            data = self._dispatch(value['op'], value['payload'])
            return {'v': 1, 'session': self.session, 'id': request_id, 'ok': True, 'data': data}
        except (EnumerationBudgetExceeded, SamplingExhausted):
            return self._error(request_id, 'budget')
        except (ValueError, TypeError, KeyError, AttributeError, StopIteration):
            return self._error(request_id, 'invalid-input')
        except Exception:
            return self._error(request_id, 'engine-failed')

    def _error(self, request_id: int | None, code: str) -> dict[str, Any]:
        return {'v': 1, 'session': self.session, 'id': request_id, 'ok': False, 'error': code}

    def _dispatch(self, op: str, p: dict[str, Any]) -> dict[str, Any]:
        if op == 'new':
            exact_keys(p, {'mode', 'stacks', 'blinds', 'button', 'seed', 'demo', 'deck', 'research'})
            mode, demo = p.get('mode', 'play'), p.get('demo', 'check-call')
            if mode not in ('play', 'spectate') or demo not in DEMO_NAMES:
                raise ValueError('Unsupported mode')
            stacks, blinds = p.get('stacks', [200, 200]), p.get('blinds', [1, 2])
            if type(stacks) is not list or len(stacks) != 2 or type(blinds) is not list or len(blinds) != 2:
                raise ValueError('Expected two seats/blinds')
            config = GameConfig(tuple(SeatConfig(SeatId(i), PlayerId(f'p{i}'), number(s, 1))
                                      for i, s in enumerate(stacks)), SeatId(number(p.get('button', 0), 0, 1)),
                                number(blinds[0], 1, 1000), number(blinds[1], 1, 1000))
            seed = number(p.get('seed', 17), 0, 2**31-1)
            if 'deck' in p:
                if p.get('research') is not True or type(p['deck']) is not str:
                    raise ValueError('Explicit research only')
                cards = parse_cards(p['deck'])
            else:
                cards = Deck(seed=seed).remaining
            meta = ReplayMetadata(self.identity, 'browser-playground-v1', 'portable-Python', seed)
            result = self.engine.start(HandId(self.session, f'hand{self.counter+1}'), config, cards, meta)
            if result.state is None:
                raise ValueError('Initialization rejected')
            self.handle = result.state
            self.counter += 1
            self.history = ()
            self.mode, self.demo, self.rng = mode, demo, Random(seed+104729)
            return self.view()
        if self.handle is None:
            raise ValueError('No active hand')
        if op in ('view', 'live'):
            exact_keys(p, set())
            if op == 'live':
                self.history = ()
            return self.view()
        if op in ('action', 'step'):
            exact_keys(p, {'binding', 'kind', 'amount'} if op == 'action' else set())
            if self.history:
                raise ValueError('Read-only replay')
            state = self.handle.snapshot
            if len(state.commands) >= 64:
                return {'rejected': 'budget', 'view': self.view()}
            actor = state.betting.snapshot.table.actor
            if actor is None:
                return {'rejected': 'settled', 'view': self.view()}
            demo_rng: Random | None = None
            if op == 'action':
                if self.mode != 'play' or actor != PlayerId('p0'):
                    return {'rejected': 'wrong-turn', 'view': self.view()}
                if p.get('binding') != selected(binding(state)):
                    return {'rejected': 'stale', 'view': self.view()}
                action = Action(ActionKind(p['kind']), p.get('amount'))
            else:
                if self.mode == 'play' and actor == PlayerId('p0'):
                    return {'rejected': 'wrong-turn', 'view': self.view()}
                observation = self.engine.observe(self.handle, actor).observation
                if observation is None:
                    raise ValueError('No selected actor')
                # Script input is exclusively selected information, not state/evaluator.
                demo_rng = Random(0)
                demo_rng.setstate(self.rng.getstate())
                action = scripted_action(observation, self.demo, demo_rng)
            result = self.engine.act(self.handle, HandRequest(binding(state), actor, action))
            if result.state is None:
                return {'rejected': result.error.value if result.error else 'engine-failed', 'view': self.view()}
            self.handle = result.state
            if demo_rng is not None:
                self.rng = demo_rng
            return self.view()
        if op == 'inspect':
            exact_keys(p, {'confirmed'}, {'confirmed'})
            if p['confirmed'] is not True:
                raise ValueError('Explicit research mode required')
            state = self._state()
            return {'research': True, 'holes': [{'player': h.player.value, 'cards': selected(h.hole_cards)}
                    for h in state.betting.snapshot.private], 'burns': selected(state.betting.snapshot.burned),
                    'undealt_count': len(state.betting.snapshot.deck_order), 'warning': 'Privileged synthetic research view'}
        if op == 'replay':
            exact_keys(p, {'partial'})
            partial = p.get('partial', False)
            if type(partial) is not bool:
                raise ValueError('Expected partial flag')
            text = dump_private_replay(self.reference, self.handle.snapshot).text
            if text is None or len(text.encode()) > 128*1024:
                return {'rejected': 'budget', 'view': self.view()}
            reconstructed = load_private_replay(self.reference, text, require_complete=not partial)
            if reconstructed.error is not None:
                return {'rejected': reconstructed.error.value, 'view': self.view()}
            self.history, self.index = reconstructed.states, 0
            return self.view()
        if op == 'seek':
            exact_keys(p, {'index'}, {'index'})
            self.index = number(p['index'], 0, len(self.history)-1)
            return self.view()
        if op == 'analysis':
            return self.analysis(p)
        raise ValueError('Unknown operation')

    def _state(self) -> FullHand:
        if self.history:
            return self.history[self.index]
        if self.handle is None:
            raise ValueError('No hand')
        return self.handle.snapshot

    def view(self) -> dict[str, Any]:
        state = self._state()
        public = self.reference.public(state).view if self.history else self.engine.public(self.handle).view  # type: ignore[arg-type]
        if public is None:
            raise ValueError('No public view')
        table = public.game.table
        own = self.reference.observe(state, PlayerId('p0')).observation if self.mode == 'play' else None
        actor_view = (self.reference.observe(state, table.actor).observation
                      if table.actor is not None and state.settlement is None else None)
        # No spectator actor own cards in JSON: only legal descriptor values are selected.
        legal = actor_view.legal if actor_view is not None else ()
        own_cards = own.player.own.hole_cards if own is not None else ()
        revealed = {h.player: h.hole_cards for h in public.game.revealed_hands}
        ledger = public.settlement
        info = (decision_information(own) if own is not None and table.actor == PlayerId('p0') and own.legal else None)
        return {'engine_version': version('poker-pro-ai'), 'rules': table.config.rules_version,
                'execution': 'trusted-engine-owned / audited replay', 'binding': selected(public.binding),
                'mode': self.mode, 'stage': public.stage.value, 'street': state.betting.round.value,
                'actor': table.actor.value if table.actor else None, 'button': table.config.button.value,
                'blinds': [table.config.small_blind, table.config.big_blind],
                'players': [{'id': p.player.value, 'name': 'You' if i == 0 and self.mode == 'play' else f'Script {i+1}',
                    'stack': p.stack, 'starting': table.config.seats[i].starting_stack,
                    'street_contribution': p.street_contribution, 'committed': p.total_contribution,
                    'folded': p.folded, 'all_in': p.all_in,
                    'cards': selected(own_cards if i == 0 and own is not None else revealed.get(p.player, ()))}
                    for i, p in enumerate(table.players)], 'board': selected(table.board), 'escrow': table.escrow,
                'legal': [{'kind': d.kind.value, 'minimum': d.minimum, 'maximum': d.maximum,
                           'amount_kind': Action(d.kind, d.minimum).amount_kind.value} for d in legal],
                'events': [{'revision': e.revision, 'kind': type(e.data).__name__, 'data': selected(e.data)} for e in public.events],
                'actions': selected(table.history), 'refunds': selected(public.refunds), 'settlement': selected(ledger),
                'final': None if ledger is None else {
                    'reason': ledger.reason.value,
                    'entries': [{'player': e.participant.player.value, 'final_stack': e.final_stack,
                                 'profit': e.profit, 'award': e.award, 'new_refund': e.new_refund,
                                 'old_returns': e.participant.recorded_returns} for e in ledger.entries],
                    'pots': [{'amount': pot.amount, 'eligible': [v.value for v in pot.layer.eligibility.players]} for pot in ledger.pots],
                    'winners': sorted({v.value for pay in ledger.payouts for v in pay.winners.players})},
                'information': selected(info), 'chip_conservation': sum(p.stack+p.total_contribution for p in table.players) == sum(s.starting_stack for s in table.config.seats),
                'zero_sum_profit': sum(e.profit for e in state.settlement.entries) == 0 if state.settlement else None,
                'replay': {'active': bool(self.history), 'index': self.index if self.history else 0, 'length': len(self.history)},
                'commands': len(state.commands), 'terminal_reason': ledger.reason.value if ledger else None}

    def analysis(self, p: dict[str, Any]) -> dict[str, Any]:
        exact_keys(p, {'method', 'samples', 'opponent', 'outs', 'draws', 'pot', 'cost'})
        state = self._state()
        view = self.reference.observe(state, PlayerId('p0')).observation
        if view is None or self.mode != 'play':
            raise ValueError('Selected player inputs required')
        cards, board = view.player.own.hole_cards, view.player.public.table.board
        known = cards+board
        hand = self.evaluator.evaluate(known) if len(known) in (5, 7) else None
        model = TerminalCall(number(p.get('pot', 150)), number(p.get('cost', 50)))
        data: dict[str, Any] = {'hand': None if hand is None else {'category': hand.value.category.name, 'kickers': selected(hand.value.kickers), 'best_five': selected(hand.best_five)},
            'hand_limit': None if hand else 'Evaluation requires exactly five or seven known cards; no preflop/turn ranking',
            'model': 'Supplied terminal call, common pot, no future spending; prior contributions sunk; not an action recommendation',
            'pot_odds': str(model.pot_odds) if model.call_cost else None,
            'break_even_equity': str(model.break_even_equity) if model.final_pot else None}
        if p.get('outs'):
            outs = parse_cards(p['outs'])
            data['draw_probability'] = str(specified_outs_probability(outs, known, number(p.get('draws', 1), 1, 2)))
        method = p.get('method', 'none')
        if method == 'none':
            return data
        if len(board) < 3:
            return {**data, 'limitation': 'Browser equity demonstration starts on the flop; no preflop enumeration'}
        supplied = p.get('opponent', '')
        if type(supplied) is not str:
            raise ValueError('Expected supplied cards')
        scenario = EquityScenario(cards, (WeightedRange.known(parse_cards(supplied)) if supplied else None,), board)
        engine = EquityEngine(self.evaluator)
        if method == 'exact':
            result = engine.exact(scenario, budget=EnumerationBudget(200, 10000))
        elif method == 'sampled':
            result = engine.monte_carlo(scenario, samples=number(p.get('samples', 100), 1, 100), max_attempts=10000, seed=12345)
        else:
            raise ValueError('Unknown method')
        valued = value_equity(result, model.equity_model)
        data.update({'equity': str(result.equity), 'method': result.method, 'outcomes': result.outcomes,
                     'assumptions': selected(result.assumptions), 'uncertainty': selected(result.uncertainty),
                     'net_ev': str(valued.net_value), 'ev_uncertainty': selected(valued.uncertainty),
                     'opponent_input': 'explicit supplied scenario' if supplied else 'uniform unknown; actual hidden cards never used'})
        return data

    def json_request(self, text: str) -> str:
        if type(text) is not str or len(text.encode()) > 16384:
            return json.dumps(self._error(None, 'budget'))
        try:
            def pairs(items: list[tuple[str, Any]]) -> dict[str, Any]:
                if len({k for k, _ in items}) != len(items):
                    raise ValueError('Duplicate JSON keys')
                return dict(items)
            value = json.loads(text, object_pairs_hook=pairs)
        except Exception:
            return json.dumps(self._error(None, 'invalid-input'))
        return json.dumps(self.request(value), separators=(',', ':'), allow_nan=False)
