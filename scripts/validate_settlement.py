"""Bounded independent per-chip oracle comparisons; no full-game coverage claim."""

import argparse
from dataclasses import replace
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import random
import subprocess

from poker_pro_ai.core.betting import apply_action, initialize, legal_actions
from poker_pro_ai.core.betting_state import BettingState
from poker_pro_ai.core.deck import Deck
from poker_pro_ai.core.evaluation import HandCategory, HandValue
from poker_pro_ai.core.game_actions import Action, ActionRequest
from poker_pro_ai.core.game_config import GameConfig, PlayerId, SeatConfig, SeatId
from poker_pro_ai.core.settlement import construct_pots, distribute
from poker_pro_ai.core.settlement_integration import settle_betting
from poker_pro_ai.core.settlement_types import Participant, RankEvidence, SettlementFailure
from poker_pro_ai.core.game_state import Phase, TerminalReason
from tests.reference.settlement_chips import reference

ROOT = Path(__file__).resolve().parents[1]


def check(values: tuple[int, ...], folded: tuple[bool, ...], ranks: tuple[int, ...], button: int) -> bool:
    ps = tuple(Participant(PlayerId(f'p{i}'), SeatId(i), max(10, v+1), max(10, v+1)-v, v, folded[i])
               for i, v in enumerate(values))
    try:
        expected, refunds, awards = reference(values, folded, ranks, button)
    except ValueError:
        try:
            construct_pots(ps)
        except SettlementFailure:
            return False
        raise AssertionError('Invalid eligibility accepted')
    plan = construct_pots(ps)
    assert [(p.amount, tuple(int(x.value[1:]) for x in p.layer.eligibility.players)) for p in plan.pots] == expected
    assert [sum(r.amount for r in plan.refunds if r.player == p.player) for p in ps] == refunds
    needed = {p for pot in plan.pots for p in pot.layer.eligibility.players}
    evidence = tuple(RankEvidence(p.player, HandValue(HandCategory.STRAIGHT, (ranks[i],)))
                     for i, p in enumerate(ps) if p.player in needed)
    reason = TerminalReason.LAST_PLAYER if folded.count(False) == 1 else TerminalReason.SHOWDOWN
    payout = distribute(plan, SeatId(button), () if reason is TerminalReason.LAST_PLAYER else evidence, reason)
    actual = [sum(a.amount for pay in payout for a in pay.allocations if a.player == p.player) for p in ps]
    assert actual == awards
    assert sum(actual)+sum(refunds) == sum(values)
    # Independently permute physical seating while keeping stable identities.
    offset = (button+1) % len(ps)
    reordered = ps[offset:]+ps[:offset]
    rotated = tuple(replace(p, seat=SeatId(i)) for i, p in enumerate(reordered))
    assert distribute(construct_pots(rotated), SeatId((button-offset) % len(ps)),
                      () if reason is TerminalReason.LAST_PLAYER else evidence, reason) == payout
    mapping = {p.player: PlayerId(f'new_{i}') for i, p in enumerate(ps)}
    renamed = tuple(replace(p, player=mapping[p.player]) for p in ps)
    new_evidence = tuple(replace(r, player=mapping[r.player]) for r in evidence)
    new_pay = distribute(construct_pots(renamed), SeatId(button),
                         () if reason is TerminalReason.LAST_PLAYER else new_evidence, reason)
    assert [[(mapping[a.player], a.amount) for a in pay.allocations] for pay in payout] == [
        [(a.player, a.amount) for a in pay.allocations] for pay in new_pay]
    return True


def reachable(max_stack: int) -> dict[str, int]:
    nodes = edges = terminals = configs = 0
    for a, b, button in product(range(1, max_stack+1), range(1, max_stack+1), range(2)):
        config = GameConfig((SeatConfig(SeatId(0), PlayerId('p0'), a),
                             SeatConfig(SeatId(1), PlayerId('p1'), b)), SeatId(button))
        pending: list[BettingState] = [initialize(config, Deck(seed=17).remaining)]
        configs += 1
        while pending:
            state = pending.pop()
            nodes += 1
            assert nodes < 100_000, 'Explicit search node budget exceeded'
            table = state.snapshot.table
            original = hash(state)
            if table.phase is Phase.TERMINAL:
                final = settle_betting(state)
                assert settle_betting(state) == final and hash(state) == original
                vals = tuple(p.total_contribution for p in table.players)
                folded = tuple(p.folded for p in table.players)
                _, refunds, awards = reference(vals, folded, (1, 1), button)
                assert [e.final_stack for e in final.result.entries] == [
                    p.stack+refunds[i]+awards[i] for i, p in enumerate(table.players)]
                assert sum(e.profit for e in final.result.entries) == 0
                assert final.previous_returns == state.returns
                terminals += 1
            for descriptor in legal_actions(state):
                amounts: tuple[int | None, ...] = (None,) if descriptor.minimum is None else tuple(
                    range(descriptor.minimum, (descriptor.maximum or descriptor.minimum)+1))
                for amount in amounts:
                    assert table.actor is not None
                    new = apply_action(state, ActionRequest(table.actor, Action(descriptor.kind, amount), table.revision))
                    assert new.state is not None and hash(state) == original
                    pending.append(new.state)
                    edges += 1
    return {'configurations': configs, 'nodes': nodes, 'accepted_edges': edges,
            'terminal_fold_settlements': terminals, 'node_budget':100_000}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--max-value', type=int, default=3)
    args = parser.parse_args()
    if not 1 <= args.max_value <= 3:
        parser.error('max-value must be 1..3 (bounded resource envelope)')
    global_rng = random.getstate()
    attempted = valid = 0
    for n in (2, 3):
        for values in product(range(args.max_value+1), repeat=n):
            for folded in product((False, True), repeat=n):
                if all(folded):
                    continue
                for ranks in product((13, 14), repeat=n):
                    for button in range(n):
                        valid += check(values, folded, ranks, button)
                        attempted += 1
    random_valid = 0
    for seed in range(20):
        rng = random.Random(seed)
        for _ in range(25):
            n = rng.randint(2, 9)
            values = tuple(rng.randint(0, 30) for _ in range(n))
            folded = tuple(rng.choice((False, False, True)) for _ in range(n))
            if all(folded):
                folded = (False,)+folded[1:]
            ranks = tuple(rng.randint(5, 14) for _ in range(n))
            random_valid += check(values, folded, ranks, rng.randrange(n))
    hu = reachable(4)
    assert random.getstate() == global_rng
    paths = [*sorted((ROOT/'src/poker_pro_ai/core').glob('settlement*.py')),
             ROOT/'scripts/validate_settlement.py',ROOT/'tests/reference/settlement_chips.py']
    output = {'source_revision':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
              'source_tree_status':subprocess.check_output(['git','status','--porcelain'],text=True).strip(),
              'source_sha256':{str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths},
              'bounded_contribution_values':[0,args.max_value], 'players':[2,3], 'rank_values':[13,14],
              'abstract_attempted':attempted,'abstract_valid':valid,'abstract_rejected':attempted-valid,
              'random_seeds':list(range(20)),'random_attempted':500,'random_valid':random_valid,
              'random_rejected':500-random_valid,'random_contributions':[0,30], 'random_players':[2,9],
              'reachable_heads_up':hu,
              'coverage':'Every non-all-folded mask, binary ranking and button in bounded abstract domain; rotation and identity relabeling for each accepted case. '
                         'Independent unit-height oracle, not production helpers. HU preflop action trees, folds only; no automatic runout or multiway betting.'}
    print(json.dumps(output,indent=2))


if __name__ == '__main__':
    main()
