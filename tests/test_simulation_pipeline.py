"""Consolidated mathematical analysis, physical simulation and actual replay.

Opponent cards are explicitly privileged fixture inputs, never a policy observation.
All actions are prescribed test scenarios; no strategic action selection is added.
"""
from dataclasses import asdict, replace
from fractions import Fraction
import random

import pytest

from poker_pro_ai.adapters.pokerkit_evaluator import PokerKitEvaluator
from poker_pro_ai.core.cards import Card, parse_cards
from poker_pro_ai.core.deck import Deck
from poker_pro_ai.core.decision_math import TerminalCall
from poker_pro_ai.core.equity import EquityEngine, EquityScenario
from poker_pro_ai.core.equity_value import value_equity
from poker_pro_ai.core.game_actions import ActionKind
from poker_pro_ai.core.hand_replay import dump_private_replay, load_private_replay, record
from poker_pro_ai.core.hand_types import HandError, HandId
from poker_pro_ai.core.information_set import decision_information
from poker_pro_ai.core.probability import enumerate_runouts
from poker_pro_ai.core.ranges import WeightedRange
from scripts.hand_workloads import configuration, metadata, verify
from scripts.readiness_workloads import Execution, Node, snapshot


def explicit_deck(tie: bool) -> tuple[Card, ...]:
    """Known holes, burns and board in physical deal order; fill all remaining cards."""
    prefix = parse_cards('2c3c4c5c6dAsKsQs7dJs8dTs' if tie else
                         'KhAsKdAd6c2c3d7h8c9sJcTc')
    return prefix + tuple(card for card in Deck().remaining if card not in prefix)


def assert_equivalent(a: Execution, b: Execution, x: Node, y: Node) -> None:
    """Compare whole state/evidence and independently check cards and cashflow."""
    state = snapshot(x)
    assert state == snapshot(y)
    assert record(state) == record(snapshot(y))
    assert a.public(x) == b.public(y)
    for seat in state.config.seats:
        assert a.observe(x, seat.player) == b.observe(y, seat.player)
    actor = state.betting.snapshot.table.actor
    if state.settlement is None:
        assert actor is not None
        view = a.observe(x, actor)
        info = decision_information(view)
        assert info == decision_information(b.observe(y, actor))
        assert info.own_cards == view.player.own.hole_cards
        assert info.legal == view.legal and info.board == view.player.public.table.board
        assert len(info.actions) == len(state.betting.snapshot.table.history)
        assert not {'hand', 'binding', 'metadata', 'seed', 'deck', 'namespace',
                    'revision', 'path'}.intersection(asdict(info))
    verify(state)


@pytest.mark.parametrize('button', [0, 1])
@pytest.mark.parametrize('stacks', [(200, 200), (7, 200), (200, 7)])
@pytest.mark.parametrize('tie', [False, True])
def test_selected_information_to_terminal_analysis_settlement_and_actual_replay(
    button: int, stacks: tuple[int, int], tie: bool,
) -> None:
    """Tie/win shares and matched common-pot EV reconcile with real final ledgers."""
    a, b = Execution('audited'), Execution('trusted')
    config, cards = configuration(stacks, button), explicit_deck(tie)
    x, y = a.start(config=config, cards=cards), b.start(config=config, cards=cards)
    initial = snapshot(x)
    # Blind positions/dealing are checked by the independent primitive reference.
    assert len(initial.betting.snapshot.private) == 2
    while snapshot(x).betting.round.value != 'river':
        assert_equivalent(a, b, x, y)
        actor = snapshot(x).betting.snapshot.table.actor
        assert actor is not None
        prescribed = next(d for d in a.observe(x, actor).legal
                          if d.kind in (ActionKind.CHECK, ActionKind.CALL))
        x = a.take(x, prescribed.kind, prescribed.minimum)
        y = b.take(y, prescribed.kind, prescribed.minimum)
    assert_equivalent(a, b, x, y)
    prebet = snapshot(x).betting.snapshot.table
    bettor = prebet.actor
    assert bettor is not None
    wager = next(p.stack for p in prebet.players if p.player == bettor)
    x, y = a.take(x, ActionKind.BET, wager), b.take(y, ActionKind.BET, wager)
    assert_equivalent(a, b, x, y)
    precall = snapshot(x)
    actor = precall.betting.snapshot.table.actor
    assert actor is not None
    view = a.observe(x, actor)
    call = next(d for d in view.legal if d.kind is ActionKind.CALL)
    assert call.minimum == call.maximum == min(wager, next(
        p.stack for p in prebet.players if p.player == actor))
    cost = call.minimum
    assert cost is not None
    own = view.player.own.hole_cards
    # Privileged fixture analysis explicitly supplies the actual opposing holding.
    opponent = next(p.hole_cards for p in precall.betting.snapshot.private if p.player != actor)
    board = view.player.public.table.board
    assert tuple(enumerate_runouts(own + opponent + board, 0)) == ((),)
    equity = EquityEngine(PokerKitEvaluator()).exact(
        EquityScenario(own, (WeightedRange.known(opponent),), board))
    assert equity.outcomes == 1 and equity.complete
    if tie:
        assert equity.player_equities == (Fraction(1, 2), Fraction(1, 2))
    # An unmatched overbet is returned, so the caller is eligible for matched chips
    # only. Raw escrow before normalization is deliberately NOT the model's pot.
    old_pot = sum(p.total_contribution for p in prebet.players)
    model = TerminalCall(old_pot + cost, cost)
    valuation = value_equity(equity, model.equity_model)
    assert valuation.source is equity and valuation.uncertainty is None
    x, y = a.take(x, ActionKind.CALL, cost), b.take(y, ActionKind.CALL, cost)
    assert_equivalent(a, b, x, y)
    final = snapshot(x)
    ledger = final.settlement
    assert ledger is not None and ledger.refund_provenance_complete
    assert sum(p.amount for p in ledger.plan.pots) == model.final_pot
    entry = next(e for e in ledger.entries if e.participant.player == actor)
    sunk = next(p.total_contribution for p in prebet.players if p.player == actor)
    assert entry.award == equity.equity * model.final_pot
    assert valuation.net_value == entry.award - cost == entry.profit + sunk
    assert sum(e.final_stack for e in ledger.entries) == sum(stacks)
    assert sum(e.profit for e in ledger.entries) == 0
    assert sum(r.amount for r in final.refunds) == max(0, wager - cost)
    assert sum(e.new_refund for e in ledger.entries) == 0  # Old returns not paid twice.
    assert a.public(x).settlement == b.public(y).settlement == ledger.observation()
    text = dump_private_replay(a.reference, final).text
    assert text is not None
    audited = load_private_replay(a.reference, text)
    trusted = b.trusted.load_replay(text)
    assert audited.error is trusted.error is None
    assert trusted.state is not None
    assert audited.states[-1] == trusted.state.snapshot == final
    assert len(audited.states) == len(final.commands) + 1
    assert dump_private_replay(a.reference, trusted.state.snapshot).text == text
    assert snapshot(x).initial_deck == initial.initial_deck and initial.commands == ()


@pytest.mark.parametrize('button', [0, 1])
@pytest.mark.parametrize('seed', [0, 20261209])
def test_seeded_and_explicit_initialization_have_identical_selected_and_replay_contracts(
    button: int, seed: int,
) -> None:
    """Both engines reproduce explicit Deck output without changing ambient RNG."""
    a, b = Execution('audited'), Execution('trusted')
    before = random.getstate()
    config, hand = configuration((200, 200), button), HandId('consolidation', 'seeded')
    meta = replace(metadata('consolidation'), seed=seed)
    slow = a.reference.seeded(hand, config, meta)
    fast = b.trusted.seeded(hand, config, meta)
    explicit = a.reference.start(hand, config, Deck(seed=seed).remaining, meta)
    assert slow.state is not None and fast.state is not None and explicit.state is not None
    assert slow.state == fast.state.snapshot == explicit.state
    assert_equivalent(a, b, slow.state, fast.state)
    text = dump_private_replay(a.reference, slow.state).text
    assert text is not None
    assert load_private_replay(a.reference, text).error is HandError.INCOMPLETE_REPLAY
    partial = b.trusted.load_replay(text, require_complete=False)
    assert partial.state is not None and partial.state.snapshot == explicit.state
    assert random.getstate() == before
