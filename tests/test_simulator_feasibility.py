"""Bounded upstream feasibility tests, not production simulation certification."""

from copy import deepcopy
import random

from scripts.simulator_feasibility import create, dealt, fixtures


def test_hand_derived_rules_fixtures_and_documented_mismatch():
    results=fixtures()
    assert results['short_big_blind_gap']=={'pp_call':2,'observed_call':1,'pp_min_raise_to':4,'observed_min_raise_to':3}


def test_research_initialization_does_not_consume_global_rng():
    before=random.getstate()
    a=create(); b=create()
    assert random.getstate()==before
    assert a.deck_cards==b.deck_cards
    assert fixtures()['upstream_reserved_shuffle_consumes_rng'] is True
    assert random.getstate()==before


def test_copy_branching_isolated_and_explicit_history_repeatable():
    a=dealt(); b=deepcopy(a)
    b.complete_bet_or_raise_to(6)
    assert a.bets==[2,1] and b.bets==[2,6]
    assert len(a.operations)<len(b.operations)
