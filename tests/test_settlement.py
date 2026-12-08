"""Independent integer accounting, evaluator boundary, integration and privacy."""

from dataclasses import FrozenInstanceError, asdict, replace
from itertools import product
import random

import pytest

from poker_pro_ai.adapters.pokerkit_evaluator import PokerKitEvaluator
from poker_pro_ai.core.betting import apply_action, initialize, open_round
from poker_pro_ai.core.cards import Card, parse_cards, standard_cards
from poker_pro_ai.core.deck import Deck
from poker_pro_ai.core.evaluation import EvaluatedHand, HandCategory, HandValue
from poker_pro_ai.core.game_actions import Action, ActionKind, ActionRequest
from poker_pro_ai.core.game_config import GameConfig, MAX_CHIPS, PlayerId, SeatConfig, SeatId
from poker_pro_ai.core.game_state import (
    Phase, PlayerState, PrivatePlayerState, SimulatorState, TableState, TerminalReason,
)
from poker_pro_ai.core.settlement import SettlementResult, construct_pots, distribute, settle
from poker_pro_ai.core.settlement_integration import SettledBettingState, settle_betting
from poker_pro_ai.core.settlement_types import (
    Allocation, ContributionLayer, Eligibility, Participant, PlayerSettlement,
    PotPayout, PotPlan, RankEvidence, Refund, SettlementError, SettlementFailure, WinnerRecord,
)
from tests.reference.settlement_chips import reference


def participants(values, folded=None, starting=None, returned=None):
    n=len(values)
    folded=folded or (False,)*n
    starting=starting or tuple(max(10,v+1) for v in values)
    returned=returned or (0,)*n
    return tuple(Participant(PlayerId(f'p{i}'),SeatId(i),starting[i],starting[i]-v,v,folded[i],returned[i])
                 for i,v in enumerate(values))


def evidence(values):
    return tuple(RankEvidence(PlayerId(f'p{i}'),HandValue(HandCategory.STRAIGHT,(v,))) for i,v in enumerate(values))


def compare_case(values, folded, ranks, button):
    ps=participants(values,folded)
    try:
        pots,refunds,awards=reference(tuple(values),tuple(folded),tuple(ranks),button)
    except ValueError:
        with pytest.raises(SettlementFailure): construct_pots(ps)
        return False
    plan=construct_pots(ps)
    assert [(p.amount,tuple(int(x.value[1:]) for x in p.layer.eligibility.players)) for p in plan.pots]==pots
    actual_refunds=[sum(r.amount for r in plan.refunds if r.player==p.player) for p in ps]
    assert actual_refunds==refunds
    needed={p for pot in plan.pots for p in pot.layer.eligibility.players}
    rank_records=tuple(r for r in evidence(ranks) if r.player in needed)
    reason=TerminalReason.LAST_PLAYER if sum(not f for f in folded)==1 else TerminalReason.SHOWDOWN
    payouts=distribute(plan,SeatId(button),() if reason is TerminalReason.LAST_PLAYER else rank_records,reason)
    actual_awards=[sum(a.amount for pay in payouts for a in pay.allocations if a.player==p.player) for p in ps]
    assert actual_awards==awards
    assert sum(actual_awards)+sum(actual_refunds)==sum(values)
    assert all(a.player in pot.layer.eligibility.players for pot,pay in zip(plan.pots,payouts) for a in pay.allocations)
    assert plan==construct_pots(ps)
    return True


class Ranks:
    def __init__(self, values, holes):
        self.values=values; self.holes=holes; self.calls=[]
    def evaluate(self,cards):
        self.calls.append(tuple(cards))
        i=next(i for i,h in enumerate(self.holes) if h.hole_cards==tuple(cards)[:2])
        return EvaluatedHand(HandValue(HandCategory.STRAIGHT,(self.values[i],)),tuple(cards)[-5:])


class Explodes:
    def evaluate(self,cards):
        raise AssertionError('private evaluator payload')


def deal(n,board='2c3d7h9sTc'):
    board=parse_cards(board)
    remaining=tuple(c for c in standard_cards() if c not in board)
    return board,tuple(PrivatePlayerState(PlayerId(f'p{i}'),remaining[2*i:2*i+2]) for i in range(n))


def showdown(values, ranks, folded=None, button=0, **kwargs):
    ps=participants(values,folded)
    board,holes=deal(len(values))
    evaluator=Ranks(ranks,holes)
    return settle(ps,SeatId(button),TerminalReason.SHOWDOWN,board,holes,evaluator,**kwargs),evaluator


def take(state,kind,amount=None):
    r=apply_action(state,ActionRequest(state.snapshot.table.actor,Action(kind,amount),state.snapshot.table.revision))
    assert r.state is not None
    return r.state


def river_origin():
    board,holes=deal(2)
    used=board+tuple(c for h in holes for c in h.hole_cards)
    rest=tuple(c for c in standard_cards() if c not in used)
    config=GameConfig.heads_up()
    players=tuple(PlayerState(s.player,s.seat,190,0,10) for s in config.seats)
    return open_round(SimulatorState(TableState(config,players,Phase.RIVER,board),holes,rest[3:],rest[:3]))


def test_layer_reference_fixture_A():
    result,evaluator=showdown((50,100,200),(14,13,12))
    assert [p.amount for p in result.plan.pots]==[150,100]
    assert result.plan.refunds==(Refund(PlayerId('p2'),100),)
    assert [e.award+e.new_refund for e in result.entries]==[150,100,100]
    assert len(evaluator.calls)==3
    assert len({cards[:2] for cards in evaluator.calls})==3
    assert [h.player.value for h in result.exposed]==['p0','p1']
    assert sum(e.profit for e in result.entries)==0


@pytest.mark.parametrize('ranks,expected',[((14,13),(200,0)),((14,14),(100,100))])
def test_equal_hu(ranks,expected):
    result,_=showdown((100,100),ranks)
    assert tuple(e.award for e in result.entries)==expected


@pytest.mark.parametrize('button,expected',[(0,(0,2,1)),(1,(0,1,2)),(2,(0,2,1))])
def test_one_odd_chip(button,expected):
    result,_=showdown((1,1,1),(14,14,14),(True,False,False),button)
    assert tuple(e.award for e in result.entries)==expected


def test_two_distinct_odd_recipients_adr4():
    result,_=showdown((1,)*5,(14,)*5,(True,True,False,False,False),0)
    assert [e.final_stack for e in result.entries]==[9,9,11,11,10]
    assert [e.award for e in result.entries]==[0,0,2,2,1]


def test_strongest_not_eligible_for_sidepot_and_folded_dead_money():
    r,_=showdown((2,4,6,6),(14,13,12,14),(False,False,False,True))
    assert [p.amount for p in r.plan.pots]==[8,6,4]
    assert [pay.winners.players for pay in r.payouts]==[(PlayerId('p0'),),(PlayerId('p1'),),(PlayerId('p2'),)]


@pytest.mark.parametrize('button',range(5))
def test_odd_order_wraparound_and_restart(button):
    assert compare_case((1,3,3,3,3),(True,False,True,False,False),(14,)*5,button)


def test_fold_no_evaluation_or_exposure():
    ps=participants((5,10),(True,False))
    result=settle(ps,SeatId(0),TerminalReason.LAST_PLAYER,evaluator=Explodes())
    assert [e.final_stack for e in result.entries]==[5,16]
    assert result.exposed==result.ranks==()
    assert result.plan.refunds==(Refund(PlayerId('p1'),5),)


def test_already_normalized_refund_and_lifecycle():
    root=initialize(GameConfig.heads_up(),Deck(seed=3).remaining)
    raised=take(root,ActionKind.RAISE,10)
    terminal=take(raised,ActionKind.FOLD)
    original=repr(terminal),hash(terminal)
    final=settle_betting(terminal,Explodes())
    assert final.previous_returns==terminal.returns
    assert sum(r.amount for r in final.previous_returns)==8
    assert not final.result.plan.refunds
    assert [e.final_stack for e in final.result.entries]==[202,198]
    assert [e.profit for e in final.result.entries]==[2,-2]
    assert final.result.entries[0].participant.recorded_returns==8
    assert final.result.entries[0].participant.covered_gross_wagers==10
    assert final.result.refund_provenance_complete
    assert final==settle_betting(terminal)
    assert original==(repr(terminal),hash(terminal))
    with pytest.raises(SettlementFailure): settle_betting(final)
    with pytest.raises(FrozenInstanceError): final.result.entries[0].award=100


def test_terminal_river_integration_trusted_origin():
    origin=river_origin()
    terminal=take(take(origin,ActionKind.CHECK),ActionKind.CHECK)
    result=settle_betting(terminal,PokerKitEvaluator())
    assert not result.result.refund_provenance_complete
    assert result.result.reason is TerminalReason.SHOWDOWN
    assert sum(e.final_stack for e in result.result.entries)==400
    assert result.result.exposed
    assert result==settle_betting(terminal,PokerKitEvaluator())
    assert not origin.snapshot.table.terminal


@pytest.mark.parametrize('state_factory',[
 lambda: initialize(GameConfig.heads_up(),Deck(seed=2).remaining),
 lambda: take(take(initialize(GameConfig.heads_up(),Deck(seed=2).remaining),ActionKind.CALL,1),ActionKind.CHECK),
 river_origin,
])
def test_reject_premature_settlement(state_factory):
    with pytest.raises(SettlementFailure) as exc: settle_betting(state_factory())
    assert exc.value.code is SettlementError.NOT_TERMINAL


def test_actual_royal_board_tie_and_privacy():
    board,holes=deal(5,'AsKsQsJsTs')
    ps=participants((1,)*5,(True,True,False,False,False))
    result=settle(ps,SeatId(0),TerminalReason.SHOWDOWN,board,holes,PokerKitEvaluator())
    assert [e.final_stack for e in result.entries]==[9,9,11,11,10]
    public=result.observation()
    assert tuple(h.player for h in public.exposed)==tuple(p.player for p in ps[2:])
    nested=asdict(public)
    assert not {'ranks','source','private','deck_order','burned','replay_seed'} & nested.keys()
    assert not hasattr(public,'ranks')
    assert 'HandValue' not in repr(result)
    assert str(holes[0].hole_cards[0]) not in repr(public)
    with pytest.raises(FrozenInstanceError): public.schema_version=2


def test_preserve_legitimate_loser_exposure_and_minimum_winners():
    result,_=showdown((5,5,5),(14,13,12),already_exposed=(PlayerId('p2'),))
    assert tuple(h.player.value for h in result.exposed)==('p0','p2')
    with pytest.raises(SettlementFailure):
        showdown((5,5,5),(14,13,12),(False,True,False),already_exposed=(PlayerId('p1'),))


@pytest.mark.parametrize('board,first,second,expected',[
 ('2c3d7h9sTc','AsAd','KhKd',0),
 ('AcAd7h9sTc','KsQd','KhJd',0),
 ('AcAd7h9sTc','KsQd','KhQs',None),
 ('2c3d4h5s9c','AsKd','6h7h',1),
])
def test_actual_kickers_ties_and_straights(board,first,second,expected):
    holes=(PrivatePlayerState(PlayerId('p0'),parse_cards(first)),PrivatePlayerState(PlayerId('p1'),parse_cards(second)))
    r=settle(participants((10,10)),SeatId(0),TerminalReason.SHOWDOWN,parse_cards(board),holes,PokerKitEvaluator())
    assert [e.award for e in r.entries]==([10,10] if expected is None else [20 if i==expected else 0 for i in range(2)])


@pytest.mark.parametrize('values,folded',[
 ((1,1),(True,True)),((0,1,1),(False,True,True)),((1,2,2),(False,True,True)),
])
def test_no_eligible_winner_rejected(values,folded):
    with pytest.raises(SettlementFailure): construct_pots(participants(values,folded))


@pytest.mark.parametrize('change',[
 {'committed':-1},{'committed':True},{'remaining':1.0},{'starting':0},
 {'remaining':MAX_CHIPS+1},{'folded':1},{'seat':0},{'player':'x'}, {'recorded_returns':-1},
])
def test_invalid_participant(change):
    with pytest.raises(ValueError): replace(participants((1,1))[0],**change)


@pytest.mark.parametrize('change',[
 {'button':SeatId(8)}, {'reason':'showdown'}, {'board':parse_cards('As')},
 {'board':list(parse_cards('AsKsQsJsTs'))}, {'private':[]}, {'already_exposed':(PlayerId('unknown'),)},
 {'refund_provenance_complete':1},
])
def test_invalid_request(change):
    board,holes=deal(2)
    kw=dict(participants=participants((1,1)),button=SeatId(0),reason=TerminalReason.SHOWDOWN,
            board=board,private=holes,evaluator=Ranks((14,13),holes))
    kw.update(change)
    with pytest.raises(SettlementFailure): settle(**kw)


@pytest.mark.parametrize('bad',[
 None, EvaluatedHand(HandValue(HandCategory.STRAIGHT,(2,)),parse_cards('AsKsQsJsTs')),
 EvaluatedHand(HandValue(HandCategory.HIGH_CARD,(14,)),parse_cards('AsKsQsJsTs')),
 EvaluatedHand(HandValue(HandCategory.ONE_PAIR,(14,13,13,12)),parse_cards('AsKsQsJsTs')),
 EvaluatedHand(HandValue(HandCategory.STRAIGHT,(14,)),(Card.parse('As'),)*5),
 EvaluatedHand(HandValue(HandCategory.STRAIGHT,(14,)),parse_cards('AsKsQsJsTs')),
])
def test_invalid_evaluator_contract_redacted(bad):
    class Bad:
        def evaluate(self,cards): return bad
    board,holes=deal(2)
    with pytest.raises(SettlementFailure) as exc:
        settle(participants((1,1)),SeatId(0),TerminalReason.SHOWDOWN,board,holes,Bad())
    assert exc.value.code is SettlementError.EVALUATOR
    assert str(exc.value)=='invalid-evaluator-result'
    assert exc.value.__cause__ is None


def test_evaluator_failure_redacted():
    board,holes=deal(2)
    with pytest.raises(SettlementFailure) as exc:
        settle(participants((1,1)),SeatId(0),TerminalReason.SHOWDOWN,board,holes,Explodes())
    assert 'private' not in str(exc.value)


def test_maximum_supply_and_no_overflow():
    ps=(Participant(PlayerId('p0'),SeatId(0),MAX_CHIPS-1,0,MAX_CHIPS-1),
        Participant(PlayerId('p1'),SeatId(1),1,0,1))
    board,holes=deal(2)
    r=settle(ps,SeatId(0),TerminalReason.SHOWDOWN,board,holes,Ranks((14,13),holes))
    assert [e.final_stack for e in r.entries]==[MAX_CHIPS,0]
    with pytest.raises(ValueError): construct_pots(ps+(Participant(PlayerId('p2'),SeatId(2),1,1,0),))


def test_zero_contributions_and_invalid_order_duplicates():
    plan=construct_pots(participants((0,0)))
    assert plan.escrow==0 and plan.pots==plan.refunds==()
    ps=participants((1,1))
    for bad in (ps[:1],list(ps),ps[::-1],(ps[0],ps[0])):
        with pytest.raises(ValueError): construct_pots(bad)
    with pytest.raises(ValueError): PotPlan(ps,())


def test_tampered_result_and_source_rejected():
    r,_=showdown((1,1),(14,13))
    with pytest.raises(ValueError): replace(r,schema_version=True)
    with pytest.raises(ValueError): replace(r,exposed=())
    with pytest.raises(ValueError): replace(r,payouts=())
    bad=PotPayout(WinnerRecord(0,(PlayerId('p0'),)),(Allocation(PlayerId('p0'),3),))
    with pytest.raises(ValueError): replace(r,payouts=(bad,))
    terminal=take(initialize(GameConfig.heads_up(),Deck(seed=1).remaining),ActionKind.FOLD)
    f=settle_betting(terminal)
    with pytest.raises(ValueError): replace(f,previous_returns=())


def test_independent_small_exhaustive():
    count=0
    for n in (2,3):
        for values in product(range(3),repeat=n):
            for folded in product((False,True),repeat=n):
                if all(folded): continue
                for ranks in product((13,14),repeat=n):
                    for button in range(n):
                        compare_case(values,folded,ranks,button);count+=1
    assert count==4752


def test_seeded_reference_rotations_and_identity_relabeling():
    rng=random.Random(20261209)
    global_before=random.getstate()
    for _ in range(150):
        n=rng.randint(2,9)
        values=tuple(rng.randint(0,8) for _ in range(n))
        folded=tuple(rng.choice((False,False,True)) for _ in range(n))
        if all(folded): folded=(False,)+folded[1:]
        ranks=tuple(rng.randint(5,14) for _ in range(n));button=rng.randrange(n)
        if not compare_case(values,folded,ranks,button): continue
        ps=participants(values,folded);plan=construct_pots(ps)
        needed={p for pot in plan.pots for p in pot.layer.eligibility.players}
        er=tuple(r for r in evidence(ranks) if r.player in needed)
        reason=TerminalReason.LAST_PLAYER if sum(not f for f in folded)==1 else TerminalReason.SHOWDOWN
        payout=distribute(plan,SeatId(button),() if reason is TerminalReason.LAST_PLAYER else er,reason)
        offset=rng.randrange(n)
        shifted=ps[offset:]+ps[:offset]
        rotated=tuple(replace(p,seat=SeatId(i)) for i,p in enumerate(shifted))
        other=distribute(construct_pots(rotated),SeatId((button-offset)%n),() if reason is TerminalReason.LAST_PLAYER else er,reason)
        assert payout==other
        mapping={p.player:PlayerId(f'new_{i}') for i,p in enumerate(ps)}
        renamed=tuple(replace(p,player=mapping[p.player]) for p in ps)
        other=distribute(construct_pots(renamed),SeatId(button),tuple(replace(r,player=mapping[r.player]) for r in er) if reason is TerminalReason.SHOWDOWN else (),reason)
        assert [[(mapping[a.player],a.amount) for a in pay.allocations] for pay in payout]==[[(a.player,a.amount) for a in pay.allocations] for pay in other]
    assert random.getstate()==global_before


@pytest.mark.parametrize('factory',[
 lambda: Eligibility((PlayerId('p0'),PlayerId('p0'))),
 lambda: Eligibility([PlayerId('p0')]),
 lambda: ContributionLayer(2,1,(PlayerId('p0'),),Eligibility((PlayerId('p0'),))),
 lambda: ContributionLayer(0,1,(PlayerId('p0'),),Eligibility((PlayerId('p1'),))),
 lambda: ContributionLayer(0,MAX_CHIPS,(PlayerId('p0'),PlayerId('p1')),Eligibility(())),
 lambda: Refund(PlayerId('p0'),0),
 lambda: Refund('p0',1),
 lambda: Allocation(PlayerId('p0'),-1),
 lambda: WinnerRecord(-1,(PlayerId('p0'),)),
 lambda: WinnerRecord(0,()),
 lambda: PotPayout(WinnerRecord(0,(PlayerId('p0'),)),()),
 lambda: Participant(PlayerId('p0'),SeatId(0),1,0,1,True),
 lambda: PlayerSettlement(participants((1,1))[0],MAX_CHIPS,0),
])
def test_contract_guards(factory):
    with pytest.raises(ValueError): factory()


@pytest.mark.parametrize('field,value',[
 ('schema_version',True), ('board',()), ('exposed',()), ('payouts',()), ('pots',()),
])
def test_public_contract_rejects_tampering(field,value):
    r,_=showdown((1,1),(14,13))
    with pytest.raises(ValueError): replace(r.observation(),**{field:value})


def test_nested_privacy_and_exposed_fold_rejection():
    r,_=showdown((1,1,1),(14,13,12),(False,False,True))
    public=r.observation()
    def walk(value):
        if isinstance(value,dict):
            for k,v in value.items():
                assert k not in ('ranks','private','deck_order','burned','replay_seed','source','snapshot','origin','evaluator')
                walk(v)
        elif isinstance(value,(tuple,list)):
            for x in value: walk(x)
    walk(asdict(public))
    board,holes=deal(3)
    assert public.exposed==(holes[0],)
    with pytest.raises(ValueError): replace(public,exposed=holes)
    with pytest.raises(ValueError): replace(r,exposed=holes)


def test_private_order_does_not_change_exposure_or_payouts():
    ps=participants((2,3,3));board,holes=deal(3)
    ev=Ranks((14,13,12),holes)
    a=settle(ps,SeatId(1),TerminalReason.SHOWDOWN,board,holes,ev)
    b=settle(ps,SeatId(1),TerminalReason.SHOWDOWN,board,holes[::-1],ev)
    assert a==b


def test_independent_validation_harness_smaller_domain():
    from scripts.validate_settlement import check,reachable
    assert check((2,4,6),(False,False,False),(14,13,12),0)
    assert not check((1,2,2),(False,True,True),(14,13,12),0)
    assert reachable(2)['terminal_fold_settlements']>0


def test_result_and_ledger_independent_branches():
    r,_=showdown((2,2,2),(14,13,12))
    tied,_=showdown((2,2,2),(14,14,14))
    assert [e.award for e in r.entries]==[6,0,0]
    assert [e.award for e in tied.entries]==[2,2,2]
    assert hash(r)!=hash(tied)


@pytest.mark.parametrize('label',['', ' ', 'x'*65, 1, None])
def test_invalid_chip_unit(label):
    with pytest.raises(SettlementFailure): showdown((1,1),(14,13),chip_unit=label)


def test_chip_unit_preserved_through_integration_and_public_ledger():
    config=replace(GameConfig.heads_up(),chip_unit='table-token')
    terminal=take(initialize(config,Deck(seed=5).remaining),ActionKind.FOLD)
    final=settle_betting(terminal)
    assert final.result.chip_unit==final.result.observation().chip_unit=='table-token'
    with pytest.raises(ValueError): replace(final,result=replace(final.result,chip_unit='other-table'))


@pytest.mark.parametrize('board',['','2c3d7h','2c3d7h9s','2c3d7h9sTc'])
def test_fold_board_lengths_never_invoke_evaluator(board):
    r=settle(participants((2,2),(True,False)),SeatId(0),TerminalReason.LAST_PLAYER,
             parse_cards(board),evaluator=Explodes())
    assert r.exposed==() and r.entries[1].award==4


def test_missing_duplicate_and_unknown_private_hands():
    board,holes=deal(2)
    ps=participants((2,2))
    for bad in ((),holes[:1],(holes[0],holes[0]),
                (holes[0],replace(holes[1],player=PlayerId('unknown')))):
        with pytest.raises(SettlementFailure):
            settle(ps,SeatId(0),TerminalReason.SHOWDOWN,board,bad,PokerKitEvaluator())


def test_showdown_integration_refund_not_credited_twice():
    base=river_origin()
    config=replace(base.origin.config,seats=(base.origin.config.seats[0],
        replace(base.origin.config.seats[1],starting_stack=100)))
    players=tuple(replace(p,stack=seat.starting_stack-p.total_contribution)
                  for p,seat in zip(base.origin.players,config.seats))
    state=open_round(replace(base.snapshot,table=replace(base.origin,config=config,players=players)))
    state=take(state,ActionKind.BET,20)
    state=take(state,ActionKind.RAISE,190)
    state=take(state,ActionKind.CALL,70)
    assert state.snapshot.table.terminal is not None
    final=settle_betting(state,PokerKitEvaluator())
    assert sum(r.amount for r in final.previous_returns)==100
    assert not final.result.plan.refunds
    assert sum(e.final_stack for e in final.result.entries)==300
    assert final==settle_betting(state,PokerKitEvaluator())
