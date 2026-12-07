# V0.2A — Cards, Decks and Hand Evaluation

Date: 2026-12-07. Status: implemented locally on
`feature/v0.2a-hand-evaluation`, awaiting review. V0.1 main and tag are preserved;
V0.2B, merge and a new version tag/release remain unauthorized. The owner has
subsequently authorized feature branch and PR publication for formal review.
The existing package version is intentionally retained until release approval.

## Scope and usage

PP owns immutable 0–51 card identifiers, rank/suit enums, strict two-character
ASCII tokens (`2`–`9`, `T`, `J`, `Q`, `K`, `A`; `c`, `d`, `h`, `s`), duplicate
checking, canonical starting classes, and local simulation decks. Unknown cards,
jokers, lowercase ranks, `10s`, comma separators and malformed tokens are rejected.
Sequence parsing accepts compact or whitespace-separated complete tokens; it does
not join fragments such as `A s`. Empty sequences are allowed outside evaluation.
Serialized sequences preserve order. Card ordering is code order, not poker strength.

```python
from poker_pro_ai.core.cards import parse_cards, starting_class, starting_combinations, starting_classes
from poker_pro_ai.core.deck import Deck
from poker_pro_ai.core.evaluation import HandEvaluator
from poker_pro_ai.adapters.pokerkit_evaluator import PokerKitEvaluator

known = parse_cards("AsKh")
assert starting_class(known) == "AKo"
assert len(starting_combinations()) == 1326
assert len(starting_classes()) == 169
remaining = Deck(excluded=known, seed=20261207)
drawn = remaining.draw(5)
evaluator: HandEvaluator = PokerKitEvaluator()
result = evaluator.evaluate(known + drawn)
# result.best_five is a deterministic five-card representative.
# Compare result.value against another result.value; suits never break ties.
```

A fresh unseeded deck retains ascending code order; it is not randomly shuffled.
Draws consume the front of the remaining sequence. Zero-card draws are allowed.
Duplicate exclusions, removal of missing cards and overdraw fail before mutation.
Seeded construction shuffles after known-card exclusions using a private RNG;
`shuffle(Random(seed))` permits explicit RNG injection. The module-global random
state is never used. Replay requires identical initial ordering, seed, interpreter
and operation sequence; no cross-Python shuffle identity is promised.

Five/seven-card evaluation accepts exactly those sizes of distinct known cards.
Seven cards use the strongest unconstrained five, as in standard Hold'em; board-only
hands are valid. Both full houses from two trips and kickers from three pairs are
handled. A royal flush is an ace-high straight flush. A wheel is five-high, and
ace-high flush/high-card kickers retain rank 14. Evaluated `.value` records compare
category first, then rank tiebreakers; the actual chosen suits cannot break ties.
Records are typed evaluator outputs rather than parsers for untrusted data.

## Dependency decision

Use the pinned optional `evaluation` extra (`pokerkit==0.7.8`) or the pinned
`requirements-dev.txt`. No mandatory dependency is added to the core-only package.
The dev requirements include PokerKit to exercise the adapter. PokerKit's installed
metadata declares Python >=3.11, no runtime dependencies and MIT licensing. The
full notice is retained in [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md).
See [ADR 0001 follow-up](decisions/0001-pokerkit.md#v02a-follow-up--2026-12-07).

The adapter preconverts all 52 cards once, uses `StandardHighHand` for five cards
and `StandardHighHand.from_game` for seven, and translates the chosen five into
PP's category/rank comparison key. The latter enumerates all 21 five-card subsets.
The core protocol contains no PokerKit types. The test-only reference classifier
uses independent rank-frequency and suit-equality logic, with no PokerKit calls or
production comparison-key helper. The small normalization step is not a second
production evaluator.

## Automated results

All commands ran against installed editable packages with pytest 8.4.2 and mypy
1.18.2. Compatibility interpreters were temporarily installed under `/tmp` using
uv 0.13.13; uv is not a project dependency. Tests use no paid services.

| Environment | Normal pytest (`-m 'not slow'`, default) | Strict mypy |
| --- | --- | --- |
| macOS arm64, CPython 3.11.18 | 106 passed, 1 deselected; 2.95 s | Passed, 10 source files |
| macOS arm64, CPython 3.12.16 | 106 passed, 1 deselected; 2.74 s | Passed, 10 source files |
| macOS arm64, CPython 3.13.18 | 106 passed, 1 deselected; 2.94 s | Passed, 10 source files |

`python -m pip check` reported no broken requirements in the main Python 3.12
virtual environment. A regular wheel built successfully and was installed without
dependencies in a clean temporary environment: core cards, deck and evaluation
contracts imported and ran while PokerKit was absent. The benchmark script also
passed strict mypy separately. `git diff --check` passed. These are local feature results;
GitHub CI for this branch has not been run. Its configuration now includes Python
3.11, 3.12 and 3.13, with exhaustive validation on 3.12. V0.1 release CI success is
historical evidence, not a substitute for feature-branch CI.

Coverage includes all 52 codes, enum/serialization round trips, invalid cards,
immutability, duplicate rejection, all 1,326 starting hands partitioned into 169
classes (13 pairs, 78 suited, 78 offsuit), class multiplicities 6/4/12, finite deck
invariants, atomic failures, local RNG isolation and repeatable draws. Hand fixtures
cover every category, wheel/Broadway, all kicker positions, multiple trips/pairs,
flush selection, board-only ties, permutations and strongest-five containment.

Ten thousand seven-card hands sampled without replacement within each hand using
`Random(20261207)` matched the independent exact max of all 21 subsets, including
category and full rank key. The returned best-five also reproduced that value in
the reference. Another 10,000 cyclic suit relabelings preserved value. A further
1,000 sampled pairs of five-card hands checked that PP comparison ordering agrees
with PokerKit ordering. Samples are deterministic correctness checks, not estimates
of failure probability and not exhaustive seven-card validation.

## Exhaustive five-card validation

Command: `python -m pytest -m slow -s` on CPython 3.12.16.
Result: **1 passed, 106 deselected**, in **23.26 s** (23.164804 s inside enumeration).
All 2,598,960 hands were classified by both the production adapter and the independent
reference; category and every kicker matched for every hand. The set contained
exactly **7,462 distinct comparison values**.

| Disjoint category | Expected | Observed |
| --- | ---: | ---: |
| Straight flush (including royal) | 40 | 40 |
| Four of a kind | 624 | 624 |
| Full house | 3,744 | 3,744 |
| Flush (excluding straight flush) | 5,108 | 5,108 |
| Straight (excluding straight flush) | 10,200 | 10,200 |
| Three of a kind | 54,912 | 54,912 |
| Two pair | 123,552 | 123,552 |
| One pair | 1,098,240 | 1,098,240 |
| High card | 1,302,540 | 1,302,540 |
| **Total** | **2,598,960** | **2,598,960** |

These references are derived in `tests/test_exhaustive.py`, not taken from the
backend: total C(52,5); straight flush 10×4; quads 13×48; full house
13×C(4,3)×12×C(4,2); flush (C(13,5)−10)×4; straight 10×(4^5−4); trips
13×C(4,3)×C(12,2)×4²; two pair C(13,2)×C(4,2)²×11×4; one pair
13×C(4,2)×C(12,3)×4³; high card (C(13,5)−10)×(4^5−4).
Ten distinct straight rank sets include the wheel and Broadway. Suits have no
strength ordering. The exhaustive loop is correctness validation, not a throughput
benchmark: it includes independent classification, assertions and bookkeeping.

## Measured performance

Command: `python scripts/benchmark_evaluation.py --hands 2000 --repeats 5`.
Environment: macOS **15.7.3**, **arm64**, CPython **3.12.16**, Clang 23.1.3,
PokerKit **0.7.8**, seed **20261207**, single Python process. CPU model and memory
were not measured; no hardware-specific portability claim is made.

Every operation had one warmup batch, then five 2,000-operation measured batches.
The same pre-generated seeded input corpus was reused across repetitions. Inputs
and raw-library card conversions were prepared outside the timed sections. PP
measurements include validation, sorting, cached card conversion, backend call and
PP output normalization. Import/startup cost is excluded. The raw-library baseline
returns library objects rather than PP records and does less boundary work.

| Operation | Median batch-mean µs/op | Operations/s from median batch |
| --- | ---: | ---: |
| PP five-card evaluation | 6.37 | 156,976 |
| PP seven-card best-five evaluation | 96.27 | 10,387 |
| Raw PokerKit five-card, preconverted | 1.32 | 757,014 |
| Raw PokerKit seven-card, preconverted | 80.57 | 12,412 |
| Fresh deck + seeded shuffle + draw seven | 18.61 | 53,731 |

Raw batch timings, interpreter/build details, input SHA-256 and evaluation-source
SHA-256 are stored in [the measurement artifact](benchmarks/v0.2a-macos-python312.json).
The artifact records the base revision because the code was uncommitted during
measurement; its source digest identifies the actual evaluated `src/**/*.py` files.
These figures are median **batch means**, not individual-request latency percentiles,
confidence intervals, best-case promises or strategic results. Background load,
interpreter, platform and input distribution can change them. No speed threshold is
asserted in tests. Re-run this script for backend comparisons on future workloads.

## Limitations and next approval gate

- Seven-card validation is sampled plus hand-worked edge cases; all C(52,7)
  combinations have not been enumerated. Five-card validation is exhaustive.
- Randomness is reproducible local simulation randomness, not a secure casino
  shuffle or a cross-version replay guarantee.
- No equity/EV, betting, side-pot allocation, game-state simulator, strategy,
  opponent model, CFR, network/API, UI, neural model or training is implemented.
- No guarantees of equilibrium, professional play, inference targets or large-scale
  simulation suitability follow from these tests. Warm lookup speed is not training
  throughput. Memory, concurrency, cold startup and search/cloning remain unmeasured.
- The project license is undecided. PokerKit's MIT license remains separate.

Review this local implementation and its optional-dependency boundary before any
merge/release. V0.2B should, only after explicit approval, define NLHE scope and
state/action contracts and validate a simulator with independent betting/payout
fixtures. The original full-simulator adoption gate remains open.

## Change inventory

The following files comprise this implementation and its review evidence:

- `.github/workflows/ci.yml`
- `AGENTS.md`
- `README.md`
- `THIRD_PARTY_NOTICES.md`
- `docs/architecture.md`
- `docs/benchmarks/v0.2a-macos-python312.json`
- `docs/decisions/0001-pokerkit.md`
- `docs/roadmap.md`
- `docs/validation-v0.2a.md`
- `pyproject.toml`
- `requirements-dev.txt`
- `scripts/benchmark_evaluation.py`
- `src/poker_pro_ai/adapters/pokerkit_evaluator.py`
- `src/poker_pro_ai/core/cards.py`
- `src/poker_pro_ai/core/deck.py`
- `src/poker_pro_ai/core/evaluation.py`
- `tests/__init__.py`
- `tests/reference/__init__.py`
- `tests/reference/high_poker.py`
- `tests/test_cards.py`
- `tests/test_deck.py`
- `tests/test_evaluation.py`
- `tests/test_exhaustive.py`

## Formal review follow-up

The [critical review](review-v0.2a.md) found no confirmed production correctness
bug. It added an automated isolated core-only import check and strengthened the
exhaustive test to verify total backend ordering of every one of the 7,462
comparison values. Final suite: **107 normal tests plus 1 slow test**. Original
106-test timing rows above describe the implementation run, not the enlarged suite.
Production source remains unchanged, so the stored benchmark source fingerprint
still matches. Remote checks at the final PR head are required before merge; see
the [review PR](https://github.com/MichelHabre/Poker-Pro-AI/pull/1) and permanent
[GitHub workflow](github-workflow.md). Intended version: **v0.2.0-alpha.1** prerelease,
subject to final approval; current package metadata stays 0.1.0.

## Release approval follow-up — 2026-12-07

The earlier review/pending statements above describe the historical validation
snapshot, not current authorization. The owner granted final V0.2A merge/publication
approval. Approved PR #1 head `5908dbb` merged as `6d62be2`, preserving all commits.
Release preparation aligns package version 0.2.0a1 with annotated semantic Git tag
v0.2.0-alpha.1. The tag targets the final validated main commit. The
[official prerelease](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.2.0-alpha.1)
records merged-main/tag CI links, final commit, validation and limitations.
Production card/deck/evaluation source and historical benchmark inputs are unchanged.
Total paid-service expenditure: **$0**. V0.2B has not begun and remains unapproved.
