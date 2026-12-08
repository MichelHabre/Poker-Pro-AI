"""Bounded search and differential comparisons only in intended agreement cases."""

import random
from unittest.mock import patch

import pytest
from pokerkit import Automation, Mode, NoLimitTexasHoldem

from poker_pro_ai.core.betting import apply_action, initialize, legal_actions
from poker_pro_ai.core.deck import Deck
from poker_pro_ai.core.game_actions import Action, ActionKind, ActionRequest
from scripts.validate_betting import exhaustive, randomized, make_config


def test_small_stack_all_amounts_search():
    counts=exhaustive(3)
    assert counts['configurations']==54 and counts['roots']==108
    assert counts['nodes']==counts['roots']+counts['accepted_edges']
    assert counts['closed_leaves']>0 and counts['rejected_requests']>0


def test_private_seeded_property_sequences():
    before=random.getstate()
    counts=randomized(20,10)
    assert counts['roots']==200 and counts['accepted_edges']>100
    assert random.getstate()==before


@pytest.mark.parametrize('button',[0,1])
@pytest.mark.parametrize('sequence',[
    ((ActionKind.CALL,1),(ActionKind.CHECK,None)),
    ((ActionKind.RAISE,10),(ActionKind.CALL,8)),
    ((ActionKind.CALL,1),(ActionKind.RAISE,10),(ActionKind.CALL,8)),
    ((ActionKind.RAISE,4),(ActionKind.RAISE,8),(ActionKind.RAISE,16),(ActionKind.CALL,8)),
])
def test_differential_compatible_preflop_sequences(button,sequence):
    # Research-only construction patch, never part of the production engine.
    before=random.getstate()
    with patch('pokerkit.state.shuffle',lambda cards:None):
        pk=NoLimitTexasHoldem.create_state((Automation.ANTE_POSTING,Automation.BLIND_OR_STRADDLE_POSTING,
                                           Automation.BET_COLLECTION),True,0,(1,2),2,(200,200),2,mode=Mode.CASH_GAME)
    pp=initialize(make_config(200,200,button,1,2),Deck(seed=53).remaining)
    mapping=(1-button,button) # upstream index0=BB,index1=SB
    for upstream,physical in enumerate(mapping):
        pk.deal_hole(''.join(map(str,pp.snapshot.private[physical].hole_cards)))
    for kind,amount in sequence:
        assert mapping[pk.actor_index]==pp.info.pending[0]
        assert pk.checking_or_calling_amount==max(d.minimum or 0 for d in legal_actions(pp) if d.kind in (ActionKind.CALL,ActionKind.CHECK))
        raise_=next((d for d in legal_actions(pp) if d.kind is ActionKind.RAISE),None)
        if raise_ is not None:
            assert (pk.min_completion_betting_or_raising_to_amount,pk.max_completion_betting_or_raising_to_amount)==(raise_.minimum,raise_.maximum)
        request=ActionRequest(pp.snapshot.table.actor,Action(kind,amount),pp.snapshot.table.revision)
        result=apply_action(pp,request);assert result.state is not None;pp=result.state
        if kind in (ActionKind.CALL,ActionKind.CHECK):pk.check_or_call()
        else:pk.complete_bet_or_raise_to(amount)
        assert [pk.stacks[mapping.index(i)] for i in (0,1)]==[p.stack for p in pp.snapshot.table.players]
        if not pp.info.complete:
            assert [pk.bets[mapping.index(i)] for i in (0,1)]==[p.street_contribution for p in pp.snapshot.table.players]
    assert pp.info.complete and pk.actor_index is None
    assert random.getstate()==before
