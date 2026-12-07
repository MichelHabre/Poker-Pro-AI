"""Reproducible local microbenchmarks; not strategic or training benchmarks.

Run: python scripts/benchmark_evaluation.py --hands 2000 --repeats 5
Inputs and conversion are prepared before timing. Adapter timing includes input
validation, conversion lookup, best-five selection and normalized output creation.
"""

import argparse
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import platform
from random import Random
from statistics import median
import subprocess
import sys
from time import perf_counter
from collections.abc import Callable

from pokerkit import Card as PKCard, StandardHighHand

from poker_pro_ai.adapters.pokerkit_evaluator import PokerKitEvaluator
from poker_pro_ai.core.cards import standard_cards, serialize_cards
from poker_pro_ai.core.deck import Deck


def measure(operation: Callable[[int], object], count: int, repeats: int) -> dict[str, object]:
    """Measure batches after a single warmup batch; retain every timing."""
    for i in range(count):
        operation(i)
    seconds = []
    for _ in range(repeats):
        start = perf_counter()
        for i in range(count):
            operation(i)
        seconds.append(perf_counter() - start)
    duration = median(seconds)
    return {'batch_seconds': seconds, 'median_microseconds_per_operation': duration/count*1e6,
            'median_operations_per_second': count/duration}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--hands', type=int, default=2000)
    parser.add_argument('--repeats', type=int, default=5)
    parser.add_argument('--seed', type=int, default=20261207)
    args = parser.parse_args()
    if args.hands <= 0 or args.repeats <= 0:
        parser.error('hands and repeats must be positive')
    rng = Random(args.seed)
    deck = standard_cards()
    fives = [tuple(rng.sample(deck,5)) for _ in range(args.hands)]
    sevens = [tuple(rng.sample(deck,7)) for _ in range(args.hands)]
    pk_fives = [tuple(PKCard.parse(serialize_cards(hand))) for hand in fives]
    pk_sevens = [tuple(PKCard.parse(serialize_cards(hand))) for hand in sevens]
    evaluator = PokerKitEvaluator()
    operations: dict[str, Callable[[int], object]] = {
        'pp_five': lambda i: evaluator.evaluate(fives[i]),
        'pp_seven': lambda i: evaluator.evaluate(sevens[i]),
        'pokerkit_five_preconverted': lambda i: StandardHighHand(pk_fives[i]),
        'pokerkit_seven_preconverted': lambda i: StandardHighHand.from_game(pk_sevens[i]),
        'fresh_deck_seeded_shuffle_draw_seven': lambda i: Deck(seed=args.seed+i).draw(7),
    }
    # Fingerprint actual evaluation sources independently of the uncommitted docs.
    files = sorted(Path('src').rglob('*.py'))
    source_hash = hashlib.sha256(b''.join(str(p).encode()+b'\0'+p.read_bytes() for p in files)).hexdigest()
    print(json.dumps({
        'python': sys.version, 'platform': platform.platform(), 'machine': platform.machine(),
        'pokerkit': version('pokerkit'), 'seed': args.seed, 'hands_per_batch': args.hands,
        'repeats': args.repeats, 'warmup_batches': 1,
        'base_revision': subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        'source_sha256': source_hash,
        'input_sha256': hashlib.sha256(''.join(serialize_cards(h) for h in fives+sevens).encode()).hexdigest(),
        'results': {name: measure(op,args.hands,args.repeats) for name,op in operations.items()},
    },indent=2))


if __name__ == '__main__':
    main()
