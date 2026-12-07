"""Showdown fixtures, independent enumeration, correct joint priors and MC checks."""

from fractions import Fraction
from itertools import permutations
from math import log, sqrt
from random import Random
import random

import pytest

from poker_pro_ai.adapters.pokerkit_evaluator import PokerKitEvaluator
from poker_pro_ai.core.cards import Card, parse_cards as cards, standard_cards
from poker_pro_ai.core.equity import (EnumerationBudget, EnumerationBudgetExceeded,
    EquityEngine, EquityScenario, NoLegalJointHoldings, SamplingExhausted)
from poker_pro_ai.core.ranges import WeightedRange as WR
from tests.reference.showdown import reference_equity

ENGINE=EquityEngine(PokerKitEvaluator())
BOARD=cards('2c3d7h9sTc')
HERO=cards('AsAd')


def weighted_fixture():
    return EquityScenario(HERO,(WR([(cards('KhKd'),1),(cards('7c7d'),2),(cards('AcAh'),3)]),),BOARD)


def conflict_fixture():
    return EquityScenario(HERO,(
        WR([(cards('KhKd'),3),(cards('7c7d'),1)]),
        WR([(cards('KhQd'),1),(cards('QsQh'),1)])),BOARD)


def assert_conservation(result):
    assert result.win_probability+result.tie_probability+result.loss_probability==1
    assert sum(result.player_equities)==1 and result.equity==result.player_equities[0]
    assert all(0<=value<=1 for value in result.player_equities)


@pytest.mark.parametrize('hand,expected', [('KhKd',(1,0,0,1)),('7c7d',(0,0,1,0)),('AcAh',(0,1,0,Fraction(1,2)))])
def test_river_guaranteed_results(hand,expected) -> None:
    result=ENGINE.exact(EquityScenario(HERO,(WR.known(cards(hand)),),BOARD))
    assert (result.win_probability,result.tie_probability,result.loss_probability,result.equity)==expected
    assert result.outcomes==1 and result.uncertainty is None and result.complete
    assert_conservation(result)


def test_hand_derived_turn() -> None:
    # Only the two remaining kings beat AA on this board; 44 legal rivers.
    scenario=EquityScenario(HERO,(WR.known(cards('KhKd')),),cards('2c3d7h9s'))
    result=ENGINE.exact(scenario)
    assert result.equity==result.win_probability==Fraction(42,44)
    assert result.loss_probability==Fraction(2,44) and result.tie_probability==0
    assert result.outcomes==44
    assert reference_equity(scenario)[1]==result.player_equities


@pytest.mark.parametrize('players',[2,3,4,6])
def test_common_board_fractional_ties(players) -> None:
    board=cards('AsKsQsJsTs')
    available=[c for c in standard_cards() if c not in board]
    holdings=[tuple(available[i:i+2]) for i in range(0,2*players,2)]
    result=ENGINE.exact(EquityScenario(holdings[0],tuple(WR.known(h) for h in holdings[1:]),board))
    assert result.equity==Fraction(1,players) and result.tie_probability==1
    assert result.player_equities==(Fraction(1,players),)*players
    assert_conservation(result)
    mc=ENGINE.monte_carlo(EquityScenario(holdings[0],tuple(WR.known(h) for h in holdings[1:]),board),samples=3,seed=11)
    assert mc.equity==Fraction(1,players)
    assert mc.uncertainty.sample_variance==0 and mc.uncertainty.normal_interval is None
    assert mc.uncertainty.hoeffding_interval[1]>float(mc.equity)


def test_only_winning_subset_splits() -> None:
    scenario=EquityScenario(cards('AhAd'),(WR.known(cards('AcAs')),WR.known(cards('QhQd'))),cards('KcKd2h3s4c'))
    result=ENGINE.exact(scenario)
    assert result.tie_probability==1 and result.equity==Fraction(1,2)
    assert result.player_equities==(Fraction(1,2),Fraction(1,2),0)


def test_weighted_and_conditioned_joint_fixtures() -> None:
    result=ENGINE.exact(weighted_fixture())
    assert (result.win_probability,result.tie_probability,result.loss_probability)==(Fraction(1,6),Fraction(3,6),Fraction(2,6))
    assert result.equity==Fraction(5,12) and result.outcomes==3
    result=ENGINE.exact(conflict_fixture())
    # Legal products are 3/8, 1/8, 1/8: hero wins only the first, hence 3/5.
    # Naive sequential range conditioning would instead produce 3/4.
    assert result.equity==Fraction(3,5) and result.outcomes==3
    assert result.equity!=Fraction(3,4)
    assert reference_equity(conflict_fixture())[1]==result.player_equities


def test_small_preflop_flop_and_unknown_references() -> None:
    hero,opponent=HERO,cards('KhKd')
    river=BOARD
    # Preflop exact is feasible after dead cards fix the remaining board universe.
    dead=tuple(c for c in standard_cards() if c not in hero+opponent+river)
    scenarios=[EquityScenario(hero,(WR.known(opponent),),(),dead)]
    # Small-state unknown opponent AND runout are jointly enumerated independently.
    available=cards('KhKdKc4h5s')
    flop=cards('2c3d7h')
    dead=tuple(c for c in standard_cards() if c not in hero+flop+available)
    scenarios.append(EquityScenario(hero,(None,),flop,dead))
    scenarios.append(EquityScenario(hero,(None,),BOARD))  # all 990 river holdings
    for scenario in scenarios:
        result=ENGINE.exact(scenario)
        events,shares,count=reference_equity(scenario)
        assert (result.win_probability,result.tie_probability,result.loss_probability)==events
        assert result.player_equities==shares and result.outcomes==count
        assert_conservation(result)


def test_player_and_suit_symmetry() -> None:
    hands=(HERO,cards('KhKd'),cards('QhQd'))
    board=cards('2c3d7h9s')
    base=ENGINE.exact(EquityScenario(hands[0],tuple(WR.known(h) for h in hands[1:]),board))
    assert base.player_equities==(Fraction(19,21),Fraction(1,21),Fraction(1,21))
    for order in permutations(range(3)):
        result=ENGINE.exact(EquityScenario(hands[order[0]],tuple(WR.known(hands[i]) for i in order[1:]),board))
        assert result.player_equities==tuple(base.player_equities[i] for i in order)
    relabel=lambda hand: tuple(Card(4*(int(c.rank)-2)+(int(c.suit)+1)%4) for c in hand)
    result=ENGINE.exact(EquityScenario(relabel(hands[0]),tuple(WR.known(relabel(h)) for h in hands[1:]),relabel(board)))
    assert result.player_equities==base.player_equities


def test_budgets_refuse_before_evaluation() -> None:
    class NeverEvaluate:
        def evaluate(self, hand): raise AssertionError('Planning must fail before evaluating')
    engine=EquityEngine(NeverEvaluate())
    for board in [(),cards('2c3d7h')]:
        with pytest.raises(EnumerationBudgetExceeded): engine.exact(EquityScenario(HERO,(None,),board))
    with pytest.raises(EnumerationBudgetExceeded):
        engine.exact(conflict_fixture(),budget=EnumerationBudget(100,1))
    for value in [0,-1,True,1.2]:
        with pytest.raises(ValueError): EnumerationBudget(value,100)


def test_impossible_and_invalid_scenarios() -> None:
    for kwargs in [dict(hero=cards('As'),opponents=(None,)),dict(hero=HERO,opponents=()),
        dict(hero=HERO,opponents=(None,),board=cards('2c')),dict(hero=HERO,opponents=(None,),dead=cards('As')),
        dict(hero=HERO,opponents=(None,),dead=tuple(c for c in standard_cards() if c not in HERO))]:
        with pytest.raises(ValueError): EquityScenario(**kwargs)
    impossible=EquityScenario(HERO,(WR.known(cards('KhKd')),WR.known(cards('KhQs'))),BOARD)
    for method in [lambda: ENGINE.exact(impossible),lambda: ENGINE.monte_carlo(impossible,samples=10,seed=1)]:
        with pytest.raises(NoLegalJointHoldings): method()
    with pytest.raises(ValueError): ENGINE.exact(EquityScenario(HERO,(WR.known(cards('AsKh')),),BOARD))


@pytest.mark.parametrize('strategy',['rejection','enumerated_joint'])
def test_mc_correct_joint_distribution_and_reproducibility(strategy) -> None:
    scenario=conflict_fixture()
    before=random.getstate()
    result=ENGINE.monte_carlo(scenario,samples=2000,seed=901,strategy=strategy)
    second=ENGINE.monte_carlo(scenario,samples=2000,seed=901,strategy=strategy)
    assert result==second and random.getstate()==before
    injected=ENGINE.monte_carlo(scenario,samples=2000,rng=Random(901),strategy=strategy)
    assert injected.equity==result.equity
    assert abs(float(result.equity-Fraction(3,5)))<sqrt(log(2/1e-10)/(2*2000))
    assert_conservation(result)
    assert result.sampling.accepted==2000
    assert result.sampling.attempts>=2000
    if strategy=='enumerated_joint': assert result.sampling.rejection_rate==0
    else: assert result.sampling.rejection_rate>0


def test_variance_small_samples_and_attempt_cap() -> None:
    scenario=weighted_fixture()
    result=ENGINE.monte_carlo(scenario,samples=5000,seed=31)
    # Population share variance is 7/24-(5/12)^2=17/144; approximate calibration.
    assert abs(result.uncertainty.sample_variance-17/144)<0.02
    assert abs(result.uncertainty.standard_error-sqrt(result.uncertainty.sample_variance/5000))<1e-15
    assert result.uncertainty.normal_interval is not None
    tiny=ENGINE.monte_carlo(scenario,samples=1,seed=3)
    assert tiny.uncertainty.sample_variance is None and tiny.uncertainty.standard_error is None
    assert tiny.uncertainty.normal_interval is None
    with pytest.raises(SamplingExhausted) as error:
        ENGINE.monte_carlo(scenario,samples=2,seed=3,max_attempts=1)
    assert error.value.accepted==1 and error.value.partial_result.complete is False
    assert error.value.partial_result.sampling.requested==2
    with pytest.raises(SamplingExhausted) as error:
        ENGINE.monte_carlo(conflict_fixture(),samples=1,seed=1,max_attempts=1)
    assert error.value.accepted==0 and error.value.partial_result is None
    high=ENGINE.monte_carlo(scenario,samples=20,seed=3,confidence=0.9999999999999999)
    assert high.uncertainty.normal_interval is not None


@pytest.mark.parametrize('kwargs',[dict(samples=0),dict(samples=True),dict(samples=1,seed=True),
    dict(samples=1,seed=1,rng=Random(1)),dict(samples=1,max_attempts=0),
    dict(samples=1,strategy='sequential'),dict(samples=1,confidence=1),dict(samples=1,confidence=float('nan'))])
def test_invalid_mc_configuration(kwargs) -> None:
    with pytest.raises(ValueError): ENGINE.monte_carlo(weighted_fixture(),**kwargs)


def test_predetermined_seed_accuracy_with_union_hoeffding_bound() -> None:
    # Fixed inputs, not fresh random experiments in CI. The bound is deliberately
    # conservative: union failure probability <=1e-9 for these 16 comparisons.
    for n in [100,500]:
        tolerance=sqrt(log(2*16/1e-9)/(2*n))
        for seed in range(8):
            result=ENGINE.monte_carlo(weighted_fixture(),samples=n,seed=seed)
            assert abs(float(result.equity-Fraction(5,12)))<tolerance


def test_mc_card_exclusions_across_players_and_runout() -> None:
    class CheckingEvaluator:
        def __init__(self):
            self.batch=[]
            self.completed=0
            self.backend=PokerKitEvaluator()
        def evaluate(self, hand):
            self.batch.append(tuple(hand))
            if len(self.batch)==3:
                board=self.batch[0][2:]
                assert len(board)==5 and all(h[2:]==board for h in self.batch)
                all_cards=board+tuple(c for h in self.batch for c in h[:2])
                assert len(set(all_cards))==11
                assert not set(cards('9sTc')).intersection(all_cards)
                self.completed+=1
                self.batch=[]
            return self.backend.evaluate(hand)
    checker=CheckingEvaluator()
    scenario=EquityScenario(HERO,(None,None),cards('2c3d7h'),cards('9sTc'))
    result=EquityEngine(checker).monte_carlo(scenario,samples=100,seed=14)
    assert checker.completed==100 and not checker.batch
    assert_conservation(result)


def test_enumerated_joint_sampling_budget_and_known_blockers() -> None:
    with pytest.raises(EnumerationBudgetExceeded):
        ENGINE.monte_carlo(conflict_fixture(),samples=1,seed=1,strategy='enumerated_joint',
                           joint_budget=EnumerationBudget(1,100))
    # Known hero removes only its colliding combo, preserving the remaining range.
    scenario=EquityScenario(HERO,(WR([(cards('AsKh'),1000),(cards('KhKd'),1)]),),BOARD)
    assert ENGINE.exact(scenario).equity==1


def test_known_flop_against_independent_full_runout_enumeration() -> None:
    scenario=EquityScenario(HERO,(WR.known(cards('KhKd')),),cards('2c3d7h'))
    result=ENGINE.exact(scenario)
    events,shares,count=reference_equity(scenario)
    assert result.equity==shares[0]==Fraction(907,990)
    assert result.outcomes==count==990
    assert (result.win_probability,result.tie_probability,result.loss_probability)==events
