"""Independent structural fixtures: no upstream simulator required by contracts."""

from dataclasses import FrozenInstanceError, asdict, replace
from enum import Enum
import json
import random

import pytest

from poker_pro_ai.core.cards import Card, parse_cards, standard_cards
from poker_pro_ai.core.game_config import GameConfig, GameVariant, MAX_CHIPS, PlayerId, SeatConfig, SeatId
from poker_pro_ai.core.game_actions import (
    Action, ActionErrorCode, ActionEvent, ActionKind, ActionRequest,
    ActionValidationError, AmountKind, BettingRound, LegalAction,
)
from poker_pro_ai.core.game_state import (
    Phase, PlayerObservation, PlayerState, PrivatePlayerState, PublicGameState,
    SimulatorState, TableState, TerminalReason, TerminalState, TransitionResult, observe,
)


def snapshot(n=2, phase=Phase.PREFLOP):
    """Hand-derived 100-BB state; no transition or PokerKit used to create it."""
    config = GameConfig(tuple(SeatConfig(SeatId(i), PlayerId(f'p{i}'), 200) for i in range(n)), SeatId(0))
    board = {Phase.PREFLOP: (), Phase.FLOP: parse_cards('AhKdQs'),
             Phase.TURN: parse_cards('AhKdQsJc'), Phase.RIVER: parse_cards('AhKdQsJcTh')}[phase]
    taken = set(board)
    holes = tuple(PrivatePlayerState(s.player, tuple(c for c in standard_cards() if c not in taken)[2*i:2*i+2])
                  for i, s in enumerate(config.seats))
    taken.update(c for p in holes for c in p.hole_cards)
    remaining = tuple(c for c in standard_cards() if c not in taken)
    burn_count = {0:0,3:1,4:2,5:3}[len(board)]
    burned, deck = remaining[:burn_count], remaining[burn_count:]
    players = tuple(PlayerState(s.player, s.seat, 198, 2, 2) for s in config.seats)
    table = TableState(config, players, phase, board, players[0].player)
    return SimulatorState(table, holes, deck, burned, 12345)


@pytest.mark.parametrize('value', ['', ' space', 'é', 'a/b', 'x'*65, None, 1, True])
def test_invalid_player_ids(value):
    with pytest.raises(ValueError): PlayerId(value)


@pytest.mark.parametrize('value', [-1,9,False,1.0,'1',None])
def test_invalid_seat_ids(value):
    with pytest.raises(ValueError): SeatId(value)


@pytest.mark.parametrize('n',range(2,10))
def test_configuration_seats_positions_and_identity(n):
    c=snapshot(n).table.config
    for button in range(n):
        r=replace(c, button=SeatId(button))
        assert r.small_blind_seat.value==(button+(n!=2))%n
        assert r.big_blind_seat.value==(r.small_blind_seat.value+1)%n
    assert len({s.player for s in c.seats})==n
    assert GameConfig.heads_up().seats[0].starting_stack==100*GameConfig.heads_up().big_blind
    assert replace(c.seats[0], seat=SeatId(8)).player==c.seats[0].player


@pytest.mark.parametrize('value',[-1,0,False,1.5,'200',MAX_CHIPS+1])
def test_bad_starting_stacks(value):
    with pytest.raises(ValueError): SeatConfig(SeatId(0),PlayerId('a'),value)


@pytest.mark.parametrize('changes',[
    {'seats':[]}, {'seats':()}, {'seats':(None,None)},
    {'button':SeatId(8)}, {'button':0}, {'small_blind':0}, {'big_blind':0},
    {'small_blind':3}, {'small_blind':True}, {'big_blind':2.0},
    {'variant':'nlhe-cash'}, {'variant':None}, {'rules_version':'v2'},
    {'schema_version':True}, {'schema_version':2}, {'chip_unit':''}, {'chip_unit':None},
])
def test_bad_configuration(changes):
    with pytest.raises(ValueError): replace(GameConfig.heads_up(),**changes)


def test_duplicate_identity_seat_order_and_total_budget():
    c=GameConfig.heads_up()
    for seats in ((c.seats[0],replace(c.seats[1],player=c.seats[0].player)),
                  tuple(reversed(c.seats)),
                  (replace(c.seats[0],starting_stack=MAX_CHIPS),c.seats[1])):
        with pytest.raises(ValueError): replace(c,seats=seats)
    # Short blind stacks can be represented; no claim they are simulated.
    assert replace(c,seats=(replace(c.seats[0],starting_stack=1),c.seats[1]))


@pytest.mark.parametrize('kind',list(ActionKind))
def test_amount_conventions(kind):
    priced=kind not in (ActionKind.FOLD,ActionKind.CHECK)
    a=Action(kind,10 if priced else None)
    assert a.amount_kind is (AmountKind.STREET_TOTAL_TO if kind is ActionKind.RAISE else
                            AmountKind.ADDITIONAL if priced else AmountKind.NONE)
    LegalAction(kind,10 if priced else None,10 if priced else None)
    ActionRequest(PlayerId('p0'),a,1)


@pytest.mark.parametrize('kind',list(ActionKind))
@pytest.mark.parametrize('bad',[0,-1,False,1.0,'2'])
def test_malformed_actions(kind,bad):
    with pytest.raises(ValueError): Action(kind,bad)


@pytest.mark.parametrize('factory',[
    lambda:Action('fold'), lambda:Action(ActionKind.CALL),
    lambda:LegalAction(ActionKind.CHECK,1,2), lambda:LegalAction(ActionKind.BET),
    lambda:LegalAction(ActionKind.CALL,1,2),lambda:LegalAction(ActionKind.RAISE,3,2),
    lambda:LegalAction(ActionKind.BET,False,2),lambda:ActionRequest('p0',Action(ActionKind.CHECK),0),
    lambda:ActionRequest(PlayerId('p0'),'check',0),lambda:ActionRequest(PlayerId('p0'),Action(ActionKind.CHECK),-1),
    lambda:ActionValidationError('illegal-action'), lambda:TransitionResult(),
    lambda:TransitionResult(state='bad'), lambda:TransitionResult(error='bad'),
])
def test_invalid_action_contracts(factory):
    with pytest.raises(ValueError):factory()


def test_history_contribution_and_raise_total_to_are_distinct():
    # A player with 2 committed raises to 10 by adding 8, not 10.
    e=ActionEvent(0,PlayerId('p0'),BettingRound.PREFLOP,Action(ActionKind.RAISE,10),8)
    assert e.contributed==8 and e.action.amount==10
    for kw in ({'contributed':11},{'contributed':0},{'all_in':1},{'round':'preflop'},
               {'sequence':True},{'player':'p0'}):
        with pytest.raises(ValueError):replace(e,**kw)
    for a,c,allin in ((Action(ActionKind.CALL,3),2,False),(Action(ActionKind.CHECK),1,False),
                      (Action(ActionKind.FOLD),0,True)):
        with pytest.raises(ValueError):ActionEvent(0,PlayerId('p0'),BettingRound.FLOP,a,c,allin)


@pytest.mark.parametrize('phase',list(Phase)[:-1])
def test_board_streets_and_card_partition(phase):
    s=snapshot(phase=phase)
    s.validate()
    assert s.table.escrow==4
    assert len(s.deck_order)+len(s.burned)+len(s.table.board)+4==52
    assert not s.table.players[0].all_in


@pytest.mark.parametrize('changes',[
    {'stack':-1},{'stack':True},{'stack':1.0},{'street_contribution':3,'total_contribution':2},
    {'total_contribution':-1},{'folded':1},{'revealed':'yes'},{'player':'p0'},{'seat':0},
    {'stack':0,'folded':True},
])
def test_invalid_player_state(changes):
    with pytest.raises(ValueError):replace(snapshot().table.players[0],**changes)


@pytest.mark.parametrize('changes',[
    {'players':[]},{'players':()},{'phase':'preflop'},{'board':[]},
    {'board':parse_cards('As')},{'board':(Card(0),Card(0))},
    {'actor':PlayerId('unknown')},{'actor':'p0'},{'schema_version':True},
    {'revision':-1},{'revision':False},{'history':[]},{'history':(None,)},
    {'terminal':TerminalState(TerminalReason.LAST_PLAYER,BettingRound.PREFLOP)},
])
def test_invalid_table_state(changes):
    with pytest.raises(ValueError):replace(snapshot().table,**changes)


def test_chip_accounting_actor_and_revelation_invariants():
    t=snapshot().table
    for p in (replace(t.players[0],stack=197),replace(t.players[0],seat=SeatId(1)),
              replace(t.players[0],player=PlayerId('different')),
              replace(t.players[0],street_contribution=1),replace(t.players[0],revealed=True),
              replace(t.players[0],folded=True),
              replace(t.players[0],stack=0,street_contribution=200,total_contribution=200)):
        with pytest.raises(ValueError):replace(t,players=(p,t.players[1]))
    allin=replace(t.players[0],stack=0,street_contribution=200,total_contribution=200)
    assert replace(t,players=(allin,t.players[1]),actor=None).players[0].all_in


@pytest.mark.parametrize('changes',[
    {'private':[]},{'private':()},{'deck_order':[]},{'deck_order':()},
    {'burned':(Card(49),)}, {'replay_seed':False},{'replay_seed':-1},
])
def test_invalid_omniscient_state(changes):
    with pytest.raises(ValueError):replace(snapshot(),**changes)


def test_duplicate_holes_and_card_collisions():
    s=snapshot(phase=Phase.FLOP)
    p=s.private[0]
    for cards in ((Card(0),Card(0)),(Card(0),),('As','Ad'),[Card(0),Card(1)]):
        with pytest.raises(ValueError):replace(p,hole_cards=cards)
    with pytest.raises(ValueError):replace(s,private=tuple(reversed(s.private)))
    for cards in ((s.table.board[0],p.hole_cards[1]),s.private[1].hole_cards):
        with pytest.raises(ValueError):replace(s,private=(replace(p,hole_cards=cards),s.private[1]))
    with pytest.raises(ValueError):replace(s,deck_order=s.deck_order+(s.burned[0],))


def test_history_round_identity_revision_and_order():
    t=snapshot(phase=Phase.FLOP).table
    e=ActionEvent(0,t.players[0].player,BettingRound.PREFLOP,Action(ActionKind.CALL,1),1)
    assert replace(t,history=(e,),revision=1)
    for event in (replace(e,sequence=1),replace(e,player=PlayerId('unknown')),replace(e,round=BettingRound.TURN)):
        with pytest.raises(ValueError):replace(t,history=(event,),revision=1)
    with pytest.raises(ValueError):replace(t,history=(e,),revision=0)
    with pytest.raises(ValueError):replace(t,history=(replace(e,round=BettingRound.FLOP),replace(e,sequence=1)),revision=2)


def test_terminal_pending_settlement_and_showdown_visibility():
    s=snapshot()
    players=(s.table.players[0],replace(s.table.players[1],folded=True))
    t=replace(s.table,phase=Phase.TERMINAL,players=players,actor=None,
              terminal=TerminalState(TerminalReason.LAST_PLAYER,BettingRound.PREFLOP))
    assert t.escrow==4 and sum(p.stack for p in t.players)+t.escrow==400
    for changes in ({'terminal':None},{'actor':players[0].player},{'players':s.table.players}):
        with pytest.raises(ValueError):replace(t,**changes)
    with pytest.raises(ValueError):TerminalState(TerminalReason.SHOWDOWN,BettingRound.TURN)
    r=snapshot(phase=Phase.RIVER)
    t=replace(r.table,phase=Phase.TERMINAL,actor=None,
              players=tuple(replace(p,revealed=True) for p in r.table.players),
              terminal=TerminalState(TerminalReason.SHOWDOWN,BettingRound.RIVER))
    result=observe(replace(r,table=t),r.private[0].player)
    assert result.public.revealed_hands==r.private
    assert TransitionResult(state=replace(r,table=t)).error is None
    error=ActionValidationError(ActionErrorCode.WRONG_ACTOR)
    assert TransitionResult(error=error).state is None
    with pytest.raises(ValueError):TransitionResult(state=r,error=error)


@pytest.mark.parametrize('phase',[Phase.PREFLOP,Phase.FLOP,Phase.TURN,Phase.RIVER])
def test_hidden_information_metamorphic_equivalence(phase):
    s=snapshot(phase=phase)
    before=observe(s,s.private[0].player)
    for seed in range(25):
        hidden=list(s.private[1].hole_cards+s.burned+s.deck_order)
        random.Random(seed).shuffle(hidden)
        hole=replace(s.private[1],hole_cards=tuple(hidden[:2]))
        n=len(s.burned)
        changed=replace(s,private=(s.private[0],hole),burned=tuple(hidden[2:2+n]),
                        deck_order=tuple(hidden[2+n:]),replay_seed=seed)
        after=observe(changed,s.private[0].player)
        assert before==after and asdict(before)==asdict(after) and repr(before)==repr(after)
        # Omniscient repr redacts private cards/deck/seed as well.
        assert repr(s)==repr(changed)
    encoded=json.dumps(asdict(before),default=lambda x:x.value if isinstance(x,Enum) else str(x),sort_keys=True)
    for forbidden in ('deck_order','burned','replay_seed','private','SimulatorState'):
        assert forbidden not in encoded
    assert not hasattr(before,'state') and not hasattr(before,'deck_order')


@pytest.mark.parametrize('observer',[PlayerId('unknown'),'p0',None])
def test_invalid_observer(observer):
    with pytest.raises(ValueError):observe(snapshot(),observer)


def test_immutability_and_no_nested_mutable_values():
    s=snapshot()
    o=observe(s,s.private[0].player)
    for obj,attr,value in ((s,'replay_seed',7),(s.table,'board',()),
                           (o,'own',s.private[1]),(o.own,'hole_cards',()),
                           (o.public.table.players[0],'stack',999),
                           (s.table.config,'big_blind',3)):
        with pytest.raises(FrozenInstanceError):setattr(obj,attr,value)
    def walk(value):
        assert not isinstance(value,(list,dict,set))
        if isinstance(value,tuple):
            for child in value:walk(child)
        elif hasattr(value,'__dataclass_fields__'):
            for field in value.__dataclass_fields__:walk(getattr(value,field))
    walk(o)


def test_projection_contract_validation():
    s=snapshot(); o=observe(s,s.private[0].player)
    for changes in ({'own':replace(o.own,player=PlayerId('unknown'))},{'schema_version':True},
                    {'public':s},{'own':'p0'}):
        with pytest.raises(ValueError):replace(o,**changes)
    with pytest.raises(ValueError):PublicGameState(s.table,(s.private[1],))
    with pytest.raises(ValueError):PrivatePlayerState('p0',parse_cards('AsAd'))


def test_observation_changes_for_legitimate_public_and_own_information():
    s=snapshot()
    a=observe(s,s.private[0].player)
    b=observe(s,s.private[1].player)
    assert a!=b and a.public==b.public and a.own!=b.own
    changed_table=replace(s.table,actor=s.table.players[1].player,revision=1)
    assert observe(replace(s,table=changed_table),s.private[0].player)!=a
    # Trade own cards with undealt cards, keeping a complete disjoint deck.
    own=replace(s.private[0],hole_cards=s.deck_order[:2])
    changed=replace(s,private=(own,s.private[1]),deck_order=s.private[0].hole_cards+s.deck_order[2:])
    assert observe(changed,own.player)!=a


def test_showdown_revealed_hand_collisions_and_mismatched_own_hand_rejected():
    s=snapshot(phase=Phase.RIVER)
    t=replace(s.table,phase=Phase.TERMINAL,actor=None,
              terminal=TerminalState(TerminalReason.SHOWDOWN,BettingRound.RIVER),
              players=tuple(replace(p,revealed=True) for p in s.table.players))
    public=PublicGameState(t,s.private)
    with pytest.raises(ValueError):
        PlayerObservation(public,replace(s.private[0],hole_cards=s.deck_order[:2]))
    with pytest.raises(ValueError):
        PublicGameState(t,(s.private[0],replace(s.private[1],hole_cards=s.private[0].hole_cards)))
    with pytest.raises(ValueError):
        replace(t,players=(replace(t.players[0],folded=True),t.players[1]))
