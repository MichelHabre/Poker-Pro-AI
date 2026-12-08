"""Bounded HU street trees and private-seeded legal sequences, not full poker.

python -m scripts.validate_betting --max-stack 5 > validation.json
No third-party simulator/evaluator used. Exact positive action amounts are scanned
both inside AND outside generated bounds in each small-stack tree node.
"""

import argparse
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import subprocess

from poker_pro_ai.core.betting import apply_action, initialize, legal_actions, open_round
from poker_pro_ai.core.betting_state import BettingState
from poker_pro_ai.core.deck import Deck
from poker_pro_ai.core.game_actions import Action, ActionKind, ActionRequest
from poker_pro_ai.core.game_config import GameConfig, PlayerId, SeatConfig, SeatId
from poker_pro_ai.core.game_state import Phase
from tests.reference.betting_ledger import Ledger

ROOT = Path(__file__).resolve().parents[1]


def make_config(a: int, b: int, button: int, sb: int, bb: int) -> GameConfig:
    return GameConfig((SeatConfig(SeatId(0), PlayerId('p0'), a),
                       SeatConfig(SeatId(1), PlayerId('p1'), b)), SeatId(button), sb, bb)


def passive_flop(state: BettingState) -> BettingState:
    """Research-only explicit preparation, not production street orchestration."""
    while not state.info.complete:
        d = next(d for d in legal_actions(state) if d.kind in (ActionKind.CHECK, ActionKind.CALL))
        actor = state.snapshot.table.actor
        assert actor is not None
        result = apply_action(state, ActionRequest(actor, Action(d.kind, d.minimum), state.snapshot.table.revision))
        assert result.state is not None
        state = result.state
    source = state.snapshot
    table = replace(source.table, phase=Phase.FLOP, actor=None, revision=source.table.revision+1,
                    players=tuple(replace(p, street_contribution=0) for p in source.table.players),
                    board=source.deck_order[1:4])
    return open_round(replace(source, table=table, burned=source.deck_order[:1], deck_order=source.deck_order[4:]))


def check_edge(parent: BettingState, child: BettingState, action: Action) -> None:
    """Independent money ledger, not a call to the production rights/reducer."""
    p = parent.snapshot.table
    q = child.snapshot.table
    actor = parent.info.pending[0]
    ledger = Ledger([x.stack for x in p.players], [x.street_contribution for x in p.players],
                    [x.total_contribution for x in p.players])
    spent = ledger.spend(actor, action.kind.value, action.amount)
    assert q.history[-1].contributed == spent
    refund = ledger.normalize() if child.info.complete else None
    added = child.returns[len(parent.returns):]
    assert tuple((e.player, e.amount) for e in added) == (() if refund is None else
           ((p.players[refund[0]].player, refund[1]),))
    assert [x.stack for x in q.players] == ledger.stacks
    assert [x.street_contribution for x in q.players] == ledger.street
    assert [x.total_contribution for x in q.players] == ledger.total
    assert all(x.stack >= 0 and x.street_contribution >= 0 for x in q.players)
    assert sum(x.stack+x.total_contribution for x in q.players) == sum(s.starting_stack for s in p.config.seats)
    assert q.revision == p.revision+1
    assert q.history[:-1] == p.history
    if q.actor is not None:
        current = next(x for x in q.players if x.player == q.actor)
        assert not current.folded and not current.all_in
    # Independent HU closure criterion, not the production pending queue:
    # last live player OR no real response against an all-in OR both acted and matched.
    live = [x for x in q.players if not x.folded]
    funded = [x for x in live if x.stack > 0]
    acted = {e.player for e in q.history[len(child.origin.history):]}
    if len(live) == 1:
        closed = True
    elif len(funded) <= 1:
        closed = not funded or funded[0].street_contribution >= max(x.street_contribution for x in live)
    else:
        closed = len(acted) == 2 and q.players[0].street_contribution == q.players[1].street_contribution
    assert child.info.complete == closed
    assert parent.snapshot.private is child.snapshot.private
    assert parent.snapshot.deck_order is child.snapshot.deck_order


def exhaustive(max_stack: int = 3) -> dict[str, int]:
    if type(max_stack) is not int or not 1 <= max_stack <= 5:
        raise ValueError('Bounded exhaustive stack limit must be1..5')
    counts = {'configurations': 0, 'roots': 0, 'nodes': 0, 'accepted_edges': 0,
              'rejected_requests': 0, 'closed_leaves': 0, 'max_depth': 0}

    def visit(state: BettingState, depth: int, bound: int) -> None:
        counts['nodes'] += 1
        counts['max_depth'] = max(counts['max_depth'], depth)
        assert depth <= bound+2  # Each paid action spends >=1; at most two checks.
        state.validate()
        if state.info.complete:
            counts['closed_leaves'] += 1
            assert not legal_actions(state) and state.snapshot.table.actor is None
            return
        actor = state.snapshot.table.actor
        assert actor is not None
        descriptions = {d.kind: d for d in legal_actions(state)}
        actions = [Action(ActionKind.FOLD), Action(ActionKind.CHECK)]
        actions += [Action(kind, amount) for kind in (ActionKind.CALL, ActionKind.BET, ActionKind.RAISE)
                    for amount in range(1, bound+2)]
        original = hash(state)
        children = []
        for action in actions:
            d = descriptions.get(action.kind)
            advertised = d is not None and (d.minimum is None or
                (action.amount is not None and d.maximum is not None and d.minimum <= action.amount <= d.maximum))
            result = apply_action(state, ActionRequest(actor, action, state.snapshot.table.revision))
            assert (result.state is not None) == advertised
            assert hash(state) == original
            if result.state is not None:
                check_edge(state, result.state, action)
                counts['accepted_edges'] += 1
                children.append(result.state)
            else:
                counts['rejected_requests'] += 1
        for child in children:
            visit(child, depth+1, bound)
        assert hash(state) == original  # Siblings never mutate their parent.

    for a in range(1, max_stack+1):
        for b in range(1, max_stack+1):
            for button in (0, 1):
                for sb, bb in ((1, 2), (2, 2), (1, 3)):
                    counts['configurations'] += 1
                    initial = initialize(make_config(a, b, button, sb, bb), Deck(seed=31).remaining)
                    for root in (initial, passive_flop(initial)):
                        counts['roots'] += 1
                        visit(root, 0, a+b)
    assert counts['closed_leaves'] > 0
    return counts


def randomized(seeds: int = 20, hands_per_seed: int = 10) -> dict[str, int]:
    counts = {'seeds': seeds, 'roots': 0, 'accepted_edges': 0, 'max_depth': 0}
    for seed in range(seeds):
        rng = Random(seed)
        for _ in range(hands_per_seed):
            a, b = rng.randint(2, 100), rng.randint(2, 100)
            state = initialize(make_config(a, b, rng.randrange(2), 1, 2), Deck(seed=seed).remaining)
            if rng.randrange(2):
                state = passive_flop(state)
            counts['roots'] += 1
            depth = 0
            while not state.info.complete:
                before = hash(state)
                table = state.snapshot.table
                assert table.actor is not None
                assert apply_action(state, ActionRequest(table.actor, Action(ActionKind.FOLD), table.revision+1)).state is None
                d = rng.choice(legal_actions(state))
                amount = None if d.minimum is None else rng.randint(d.minimum, d.maximum if d.maximum is not None else d.minimum)
                action = Action(d.kind, amount)
                result = apply_action(state, ActionRequest(table.actor, action, table.revision))
                assert result.state is not None and hash(state) == before
                check_edge(state, result.state, action)
                state = result.state
                depth += 1
                counts['accepted_edges'] += 1
                assert depth <= a+b+2
            counts['max_depth'] = max(counts['max_depth'], depth)
    return counts


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--max-stack', type=int, default=5)
    args = parser.parse_args()
    paths = [*sorted((ROOT/'src/poker_pro_ai/core').glob('betting*.py')),
             ROOT/'scripts/validate_betting.py', ROOT/'tests/reference/betting_ledger.py']
    print(json.dumps({'scope': 'heads-up individual streets only; no full NLHE exhaustiveness',
                      'source_revision': subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
                      'source_sha256': {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths},
                      'max_starting_stack': args.max_stack, 'blinds': [[1,2],[2,2],[1,3]],
                      'buttons': [0,1], 'rounds': ['preflop','flop'],
                      'exhaustive': exhaustive(args.max_stack),
                      'randomized': randomized(), 'seeds': list(range(20))}, indent=2))


if __name__ == '__main__':
    main()
