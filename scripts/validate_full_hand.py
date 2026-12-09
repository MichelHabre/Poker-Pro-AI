"""Bounded complete heads-up trees, seeded legal paths, invalid requests and replay."""

import argparse
from dataclasses import replace
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import random
import subprocess
from time import perf_counter

from poker_pro_ai.core.game_actions import Action, ActionKind
from poker_pro_ai.core.game_config import MAX_CHIPS
from poker_pro_ai.core.hand_engine import binding
from poker_pro_ai.core.hand_replay import dump_private_replay, load_private_replay
from poker_pro_ai.core.hand_types import BranchId, FullHand, HandError, HandRequest
from scripts.hand_workloads import ENGINE, new_hand, take, verify

ROOT = Path(__file__).resolve().parents[1]


def round_trip(state: FullHand, complete: bool = True) -> None:
    text = dump_private_replay(ENGINE,state).text
    assert text is not None
    actual = load_private_replay(ENGINE,text,require_complete=complete)
    assert actual.error is None and actual.states[-1] == state
    for p in state.config.seats:
        assert ENGINE.observe(actual.states[-1],p.player) == ENGINE.observe(state,p.player)


def reject_invalid(state: FullHand) -> int:
    actor = state.betting.snapshot.table.actor
    assert actor is not None
    request = HandRequest(binding(state),actor,Action(ActionKind.CALL,MAX_CHIPS))
    original = hash(state)
    for invalid, expected in (
        (request,HandError.ILLEGAL),
        (replace(request,binding=replace(request.binding,revision=request.binding.revision-1)),HandError.STALE),
        (replace(request,binding=replace(request.binding,path='0'*64)),HandError.WRONG_BRANCH),
    ):
        outcome = ENGINE.act(state,invalid)
        assert outcome.state is None and outcome.error is expected and hash(state) == original
    return 3


def bounded(max_stack: int = 3, seeds: tuple[int, ...] = (17,29), source: str = 'test-fixture') -> dict[str,object]:
    if not 1 <= max_stack <= 3:
        raise ValueError('Bounded max_stack must be1..3')
    nodes = edges = configs = rejections = replays = 0
    reasons = {'last-player':0,'showdown':0}
    max_depth = 0
    for a,b,button,seed in product(range(1,max_stack+1),range(1,max_stack+1),range(2),seeds):
        root = new_hand((a,b),button,seed,configs,source)
        configs += 1
        pending = [root]
        while pending:
            state = pending.pop()
            nodes += 1
            assert nodes <= 20_000,'Explicit full-tree node budget exceeded'
            max_depth = max(max_depth,len(state.commands))
            verify(state)
            if state.settlement is not None:
                reasons[state.settlement.reason.value] += 1
                round_trip(state)
                replays += 1
                continue
            rejections += reject_invalid(state)
            actor = state.betting.snapshot.table.actor
            assert actor is not None
            view = ENGINE.observe(state,actor).observation
            assert view is not None
            original = hash(state)
            for descriptor in view.legal:
                amounts: tuple[int | None,...] = (None,) if descriptor.minimum is None else tuple(
                    range(descriptor.minimum,(descriptor.maximum or descriptor.minimum)+1))
                for amount in amounts:
                    pending.append(take(state,descriptor.kind,amount))
                    edges += 1
                    assert hash(state) == original
    return {'max_starting_stack':max_stack,'deck_seeds':seeds,'configuration_count':configs,
            'nodes':nodes,'accepted_edges':edges,'rejected_requests':rejections,
            'complete_hands':sum(reasons.values()),'terminal_reasons':reasons,
            'complete_replay_comparisons':replays,'max_player_actions':max_depth,'node_budget':20_000}


def randomized(seeds: tuple[int,...] = tuple(range(20)), hands_per_seed: int = 5, source: str = 'test-fixture') -> dict[str,object]:
    completed = accepted = rejections = replays = sibling_rejections = 0
    reasons = {'last-player':0,'showdown':0}
    streets: dict[str,int] = {}
    max_actions = 0
    before = random.getstate()
    for seed in seeds:
        rng = random.Random(seed)
        for index in range(hands_per_seed):
            state = new_hand((rng.randint(1,40),rng.randint(1,40)),rng.randrange(2),rng.randrange(2**31),10_000+completed,source)
            verify(state)
            if state.settlement is None:
                left = ENGINE.fork(state,BranchId('left')).state
                right = ENGINE.fork(state,BranchId('right')).state
                assert left is not None and right is not None
                actor = left.betting.snapshot.table.actor
                assert actor is not None
                assert ENGINE.act(right,HandRequest(binding(left),actor,Action(ActionKind.FOLD))).error is HandError.WRONG_BRANCH
                round_trip(left,False);round_trip(right,False)
                replays += 2;sibling_rejections += 1
            while state.settlement is None:
                assert len(state.commands) < 64,'Random path action budget exceeded'
                rejections += reject_invalid(state)
                round_ = state.betting.round.value
                streets[round_] = streets.get(round_,0)+1
                actor = state.betting.snapshot.table.actor
                assert actor is not None
                view = ENGINE.observe(state,actor).observation
                assert view is not None
                # Declared research schedules: passive, max wager, early fold, random.
                if index%4 == 0:
                    descriptor = next(d for d in view.legal if d.kind in (ActionKind.CALL,ActionKind.CHECK))
                elif index%4 == 1:
                    descriptor = view.legal[-1]
                elif index%4 == 2:
                    descriptor = view.legal[0]
                else:
                    descriptor = rng.choice(view.legal)
                amount = None if descriptor.minimum is None else (
                    descriptor.maximum if index%4 == 1 else rng.randint(descriptor.minimum,descriptor.maximum or descriptor.minimum))
                state = take(state,descriptor.kind,amount)
                accepted += 1
                verify(state)
            assert state.settlement is not None
            round_trip(state);replays += 1
            reasons[state.settlement.reason.value] += 1
            completed += 1
            max_actions = max(max_actions,len(state.commands))
    assert random.getstate() == before
    return {'seeds':seeds,'hands_per_seed':hands_per_seed,'complete_hands':completed,
            'accepted_actions':accepted,'rejected_requests':rejections,'sibling_wrong_branch_rejections':sibling_rejections,
            'replay_comparisons_including_two_partial_siblings':replays,'terminal_reasons':reasons,
            'decision_streets':streets,'max_player_actions':max_actions,'action_budget_per_hand':64,
            'stack_range':[1,40],'deck_seed_range':[0,2**31-1],
            'selection':'index%4: passive, maximum available wager, fold, private-seeded descriptor/amount. Research coverage, no strategy.'}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--max-stack',type=int,default=3)
    args = parser.parse_args()
    start = perf_counter()
    source = subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
    exact = bounded(args.max_stack,source=source)
    sampled = randomized(source=source)
    paths = [*sorted((ROOT/'src/poker_pro_ai/core').glob('hand_*.py')),
             ROOT/'scripts/validate_full_hand.py',ROOT/'scripts/hand_workloads.py',ROOT/'tests/reference/full_hand.py']
    data = {'source_revision':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
            'source_tree_status':subprocess.check_output(['git','status','--porcelain'],text=True).strip(),
            'source_sha256':{str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths},
            'bounded':exact,'randomized':sampled,'seconds':perf_counter()-start,
            'limits':'Finite heads-up full-hand trees and100 sampled hands; no exhaustive NLHE/multiway/training claim. '
                     'Independent primitive cashflow/card-consumption checks and existing independent best-of21 evaluator/per-chip payouts. '
                     'Every accepted boundary plus all card/spending/refund event evidence checked; replay reconstructs terminal paths and random sibling prefixes.'}
    print(json.dumps(data,indent=2))


if __name__ == '__main__':
    main()
