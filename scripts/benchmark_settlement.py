"""Measured settlement workloads; accounting, cached values and actual evaluator.

python -m scripts.benchmark_settlement > docs/benchmarks/v0.3c-macos-python312.json
Includes normal input/result validation. No timing assertions or optimization.
"""

import argparse
from collections.abc import Callable, Iterable
from functools import partial
from hashlib import sha256
import json
from pathlib import Path
import platform
from typing import cast

from poker_pro_ai.adapters.pokerkit_evaluator import PokerKitEvaluator
from poker_pro_ai.core.betting import apply_action, initialize, open_round
from poker_pro_ai.core.cards import Card, parse_cards, standard_cards
from poker_pro_ai.core.deck import Deck
from poker_pro_ai.core.evaluation import EvaluatedHand, HandEvaluator
from poker_pro_ai.core.game_actions import Action, ActionKind, ActionRequest
from poker_pro_ai.core.game_config import GameConfig, PlayerId, SeatId
from poker_pro_ai.core.game_state import Phase, PlayerState, PrivatePlayerState, SimulatorState, TableState, TerminalReason
from poker_pro_ai.core.settlement import construct_pots, settle
from poker_pro_ai.core.settlement_integration import settle_betting
from poker_pro_ai.core.settlement_types import Participant
from scripts.benchmark_betting import command, measure

ROOT = Path(__file__).resolve().parents[1]


class Precomputed:
    """Lookup precomputed actual evaluated results; not an alternate evaluator."""
    def __init__(self, hands: tuple[PrivatePlayerState, ...], board: tuple[Card, ...]) -> None:
        evaluator = PokerKitEvaluator()
        self.results = {h.hole_cards+board:evaluator.evaluate(h.hole_cards+board) for h in hands}

    def evaluate(self, cards: Iterable[Card]) -> EvaluatedHand:
        return self.results[tuple(cards)]


def fixture(values: tuple[int, ...], folded: tuple[bool, ...] | None = None,
            royal: bool = False) -> tuple[tuple[Participant, ...], tuple[Card, ...], tuple[PrivatePlayerState, ...]]:
    board = parse_cards('AsKsQsJsTs' if royal else '2c3d7h9sTc')
    rest = tuple(c for c in standard_cards() if c not in board)
    ps = tuple(Participant(PlayerId(f'p{i}'),SeatId(i),200,200-v,v,False if folded is None else folded[i])
               for i,v in enumerate(values))
    holes = tuple(PrivatePlayerState(p.player,rest[2*i:2*i+2]) for i,p in enumerate(ps))
    return ps,board,holes


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--count',type=int,default=300)
    parser.add_argument('--repeats',type=int,default=5)
    args = parser.parse_args()
    if args.count <= 0 or args.repeats <= 0:
        parser.error('Positive operation/batch counts required')
    hu,board,holes = fixture((100,100))
    three,_,_ = fixture((50,100,150))
    nine,board9,holes9 = fixture(tuple(range(10,100,10)))
    tied,royal,tieholes = fixture((1,)*5,(True,True,False,False,False),True)
    fold = tuple(Participant(p.player,p.seat,p.starting,p.remaining,p.committed,i==0)
                 for i,p in enumerate(hu))
    actual = PokerKitEvaluator()
    cached = Precomputed(holes,board)
    cached9 = Precomputed(holes9,board9)
    cached_tie = Precomputed(tieholes,royal)
    hu_job = partial(settle,hu,SeatId(0),TerminalReason.SHOWDOWN,board,holes,cached)
    result = hu_job()
    initial = initialize(GameConfig.heads_up(),Deck(seed=17).remaining)
    actor = initial.snapshot.table.actor
    assert actor is not None
    folded = apply_action(initial,ActionRequest(actor,Action(ActionKind.FOLD),0)).state
    assert folded is not None
    used = board+tuple(c for h in holes for c in h.hole_cards)
    rest = tuple(c for c in standard_cards() if c not in used)
    config = GameConfig.heads_up()
    players = tuple(PlayerState(s.player,s.seat,190,0,10) for s in config.seats)
    river = open_round(SimulatorState(TableState(config,players,Phase.RIVER,board),holes,rest[3:],rest[:3]))
    for _ in range(2):
        actor = river.snapshot.table.actor
        assert actor is not None
        next_ = apply_action(river,ActionRequest(actor,Action(ActionKind.CHECK),river.snapshot.table.revision)).state
        assert next_ is not None
        river = next_
    jobs: dict[str,Callable[[],object]] = {
        'construct_hu':partial(construct_pots,hu),
        'construct_three_levels':partial(construct_pots,three),
        'construct_nine_levels':partial(construct_pots,nine),
        'fold_no_evaluation':partial(settle,fold,SeatId(0),TerminalReason.LAST_PLAYER),
        'showdown_hu_precomputed':hu_job,
        'showdown_hu_actual':partial(settle,hu,SeatId(0),TerminalReason.SHOWDOWN,board,holes,actual),
        'showdown_nine_precomputed':partial(settle,nine,SeatId(0),TerminalReason.SHOWDOWN,board9,holes9,cached9),
        'showdown_nine_actual':partial(settle,nine,SeatId(0),TerminalReason.SHOWDOWN,board9,holes9,actual),
        'multiple_odd_chips_precomputed':partial(settle,tied,SeatId(0),TerminalReason.SHOWDOWN,royal,tieholes,cached_tie),
        'validate_result':result.validate,
        'two_identical_calculations':lambda:(hu_job(),hu_job()),
        'public_projection':result.observation,
        'integrate_terminal_fold':partial(settle_betting,folded),
        'integrate_river_precomputed':partial(settle_betting,river,cast(HandEvaluator,cached)),
        'integrate_river_actual':partial(settle_betting,river,actual),
        'betting_terminal_history_audit_only':river.validate,
    }
    measurements = {name:measure(job,args.count,args.repeats) for name,job in jobs.items()}
    import tracemalloc
    tracemalloc.start()
    retained = [hu_job() for _ in range(100)]
    current,peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    paths = [*sorted((ROOT/'src/poker_pro_ai/core').glob('settlement*.py')),
             ROOT/'src/poker_pro_ai/core/evaluation.py',ROOT/'src/poker_pro_ai/adapters/pokerkit_evaluator.py',
             ROOT/'scripts/benchmark_settlement.py',ROOT/'scripts/benchmark_betting.py']
    data = {'source_revision':command('git','rev-parse','HEAD'), 'source_tree_status':command('git','status','--porcelain'),
            'source_sha256':{str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths},
            'python':platform.python_version(),'platform':platform.platform(),
            'hardware':command('sysctl','-n','machdep.cpu.brand_string'),'memory_bytes':command('sysctl','-n','hw.memsize'),
            'pokerkit':'0.7.8','hu_contributions':[100,100],'three_contributions':[50,100,150],
            'nine_contributions':list(range(10,100,10)),'starting_stacks':200,
            'board':[str(c) for c in board], 'board_royal':[str(c) for c in royal],
            'methodology':'20 warmup operations; five batches of 300 by default; median batch means and reciprocal throughput. '
                          'Prepared inputs, actual-value precomputation and imports excluded; normal validation and output construction INCLUDED. '
                          'Actual workloads call PokerKit per required player per settlement. Precomputed workloads use lookup of actual results. '
                          'Single process, default GC, outputs discarded. Separate50 single-operation tracemalloc peaks and100 retained results; NOT RSS. '
                          'Not cold-start/percentile/full decision/full simulator/training throughput.',
            'measurements':measurements,
            'retained100_results':{'count':len(retained),'incremental_traced_bytes':current,'peak_traced_bytes':peak}}
    print(json.dumps(data,indent=2))


if __name__ == '__main__':
    main()
