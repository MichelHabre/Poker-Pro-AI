# V0.3C — Pot Construction, Winner Determination & Settlement

Date: 2026-12-08. Status: authorized implementation, local validation and PR
publication; not merged/released. Branch feature/v0.3c-pot-settlement from validated
alpha.2 commit 887b18291cfcf4b35f82c01dd4b02ebe67cd10e6. Package stays 0.3.0a2;
intended after final approval: v0.3.0-alpha.3 / Python 0.3.0a3. No V0.3D work.

## Accounting and schema

[ADR 0006](decisions/0006-settlement-accounting.md) was committed before production
implementation. All prior production modules, reports, ADRs, mathematical references
and benchmark artifacts remain unchanged. Rules nlhe-cash-v1 retain the previous
text verbatim with appended settlement/exposure clarifications only.

For each participant S=starting, R=remaining, C=net committed escrow, U=recorded
previous unmatched returns: R+C=S. Prior U is already in R and excluded from C.
Covered gross wagers=C+U, not necessarily whole-hand historical wagers. In particular,
imported postflop origins do not supply earlier-street refunds, and completeness is
explicitly false. Never reconstruct purported complete gross history from net escrow.

Sort distinct positive contribution caps c_j with c_0=0. Each layer amount is
(c_j-c_(j-1))*count(C_i>=c_j). Contributors include folded dead money; eligibility
contains only nonfolded contributors reaching the cap. Single-contributor layers
are new refunds N; multi-contributor layers are contested pots. Reject contested
layers with no eligible winner. Zero commitments create no zero/empty contested pot.
This is structural accounting, not proof of legally reachable multiway history.

For each pot compare HandValue among eligible players; ties split by P//N with
P%N extra chips to distinct winners clockwise strictly after button, wrapping.
Restart independently for every pot; preserve PP's ADR 0004 two-remainder fixture.
No floating-point payouts, rake, estimated common-pot equity or duplicate evaluator.

Final F=R+new refund+awards; net hand profit F-S. Derive totals or cross-check:
- Sum pots + new refunds = net escrow.
- Sum allocations per pot = pot amount.
- Sum remaining + net escrow = starting supply before settlement.
- Sum final stacks = starting supply; sum hand profit = 0.
- Each amount and aggregate chip supply respects existing integer/2^63-1 bounds.
  Historical covered gross turnover may exceed initial bankroll through re-wagers;
  it is provenance, never newly distributable supply.

New settlement schema 1 composes existing PlayerId/SeatId and terminal reason enum;
game schema 1 and betting schema 2 are preserved. Immutable/slotted contracts cover
Participant, Eligibility, ContributionLayer, ContestedPot, Refund, PotPlan,
WinnerRecord, Allocation, PotPayout, PlayerSettlement, RankEvidence,
SettlementResult, SettlementObservation and SettledBettingState. SettlementError /
SettlementFailure provide fixed payload-free failure codes. Final/public ledgers
preserve a validated chip-unit label. Entries/final balances/profit are derived.

## Winner determination and exposure

Showdown requires a distinct complete five-card board and eligible private hands.
The existing HandEvaluator port is injected; each required eligible hand is evaluated
once per settlement, with cached comparisons across pots. Check EvaluatedHand type,
HandValue category/kicker shape, immutable five-card representative, uniqueness and
membership in supplied seven cards. Semantic evaluation remains the provider's
responsibility, not a duplicated core evaluator. Retained exhaustive/independent
mathematical validation and actual PokerKit tests support that boundary.

Different pots can have different winners; stronger hands ineligible for side pots
cannot win them. Sole-survivor fold termination does not call an evaluator or need
a complete board. Fixed errors suppress private evaluator exception payloads.

At showdown expose exactly all hands winning a contested pot plus legitimately
already exposed nonfolded hands, ordered by seat. This deterministic minimum
implements existing mandatory winning-hand exposure, not a new mucking/turn-order
rule. Folded hands stay private; fold termination exposes none. Rank evidence is
privileged and repr-redacted. observation() projects selected immutable financial
records, board and exposed hands only; no loser ranks, private snapshot, deck,
burns, RNG/seed, evaluator object or debug data. Generic dataclass serialization of
privileged input/result is NOT a policy projection. Public constructors also reject
inconsistent financial records, folded exposure and missing winning exposures.

## Heads-up integration and lifecycle

settle_betting accepts only validated closed terminal-awaiting-settlement BettingState.
Early closed/all-in streets still await external runout; no premature showdown.
Last-player and completed-river reasons remain distinct. Original state never changes.
Previously issued ChipReturn events retain their revisions in the settled wrapper;
Participant records covered old returns, but new layers consume only net contributions.
Both preflop fold refund and river capped-call refund regressions prove no double credit.

SettledBettingState is a different immutable type with final absolute balances,
not a new pre-settlement TableState and not an additive bankroll command. Repeated
calculation over the original returns an identical result; passing an already-settled
wrapper is rejected. There is no mutable apply-payout operation. Future orchestration
must add unique hand/application identity before introducing external mutable
bankrolls. No claim of persistence/idempotency across an unimplemented external service.
Imported postflop origins remain trusted for previous dealing/hand provenance.

## Independent validation

The unit-height oracle in tests/reference/settlement_chips.py imports **no PP or
PokerKit helpers**. It visits each bounded integer chip height, groups contributor
sets, and distributes chips round-robin among tied winners; production uses distinct
cap intervals and quotient/remainder. No correctness claim relies solely on PokerKit.

Hand-derived fixtures cover 50/100/200 -> main150/side100/refund100, distinct main/
side winners and receipts150/100/100; HU200 sole/tied payouts; three-chip/folded
odd-chip fixture; ADR0004 five-chip/three-winner final [9,9,11,11,10]; separate
side-pot eligibility, folded strongest hands, board-only ties, exact kicker ties,
wheel/straight comparisons, zero participants, max supply, malformed units/types,
missing/duplicate cards, malformed evaluator outputs, immutable repeats/branches,
premature terminal requests, privacy/debug/public-contract and provenance guards.

[Raw bounded evidence](benchmarks/v0.3c-bounded-validation.json), command
`python -m scripts.validate_settlement`:
- n=2,3, contributions0..3, every non-all-folded mask, each binary rank assignment
  13/14, every button: **11,136 attempted; 10,128 valid, 1,008 rejected** for empty
  contested eligibility. Compare layer amount/eligibility, refunds, awards and
  conservation. Every valid case additionally checks seat rotation and identity
  relabeling. Normal CI uses a smaller domain0..2 (4,752 attempted) and sampled cases.
- Private seeds0..19, 25 cases each, n2..9, contributions0..30, ranking5..14:
  **500 attempted, 461 valid, 39 rejected**, with the same reference, rotation and
  identity checks. Global RNG state unchanged.
- Reachable heads-up preflop action trees: starting stacks1..4, both buttons,
  blinds1/2, seed17; **32 configurations, 132 nodes, 100 accepted edges, 42 terminal
  fold settlements**, explicit100,000-node budget. Independent final balances and
  previous refunds checked; immutable repeat results. Nonterminal closed streets
  stop without inventing runout. CI runs the smaller stack1..2 tree.
- Actual river integration is separately tested using trusted prepared origins,
  including a100-chip normalized refund, and is not claimed reachable via complete
  automatic hand orchestration. Twelve-call concurrency evidence is historical
  V0.3B, not a new concurrent settlement/training validation.

Coverage is finite contribution/rank domains and deterministic samples, not full
NLHE, exhaustive multiway game trees, all boards or legal-history certification.

## Executed checks

Local Apple M4 Max/macOS15.7.3 arm64, CPython3.12.16, pytest8.4.2/mypy1.18.2,
PokerKit0.7.8. **619 normal tests** (529 retained plus90 new), one slow deselected, **11.01s** and one separately
marked exhaustive test. Strict mypy passes25 production modules and13 scripts.
The final slow test passed: **one passed, 619 deselected in25.46s**.
Core-only and optional-PokerKit isolated wheel smoke cover contribution layers,
terminal-fold ledger, repeated calculation and actual showdown, at unchanged0.3.0a2.
Dependency consistency passes. Remote CI now exercises both core-only and
optional-PokerKit installed-wheel modes on every supported Python version. Final commands/timings and exact-head Python3.11–3.13
branch/PR CI links are recorded in the PR publication follow-up; no older green run
substitutes for actual final-head validation.

The slow test retains exhaustive **2,598,960 five-card hands**, exact category/full
comparison keys and complete ordering of **7,462 values**. Existing independent
sampled seven-card, equity/EV, betting and architecture regressions remain.

```sh
python -m pytest
python -m pytest -m slow -s
python -m mypy
python -m mypy scripts/*.py
python -m pip check
python -m scripts.validate_settlement
python -m scripts.benchmark_settlement
```

## Measured performance and memory

[Raw final-source measurements](benchmarks/v0.3c-macos-python312.json): Apple M4 Max,
36GiB, macOS15.7.3 arm64, CPython3.12.16/PokerKit0.7.8. 200 starting chips/player;
HU contributions100/100, three levels50/100/150, nine levels10..90. Explicit fixed
2c3d7h9sTc board; multiple-odd-chip fixture uses AsKsQsJsTs. Integration fold uses
explicit Deck seed17; prepared river has10 prior chips each and two check actions.

20 warmups; five300-operation timed batches, median batch means and reciprocal
operations/s; default GC, discarded results. Prepared inputs, imports and cached
actual HandValues excluded; output construction and **normal validation included**.
Precomputed workloads look up actual PokerKit results; actual workloads invoke the
existing evaluator for each required player. Separate50 single-operation
tracemalloc peaks; not RSS or whole-process memory. One process, no cold-start,
latency percentiles, concurrency, full decision/simulator or training throughput.

| Workload | Median µs/op | ops/s | Separate traced peak bytes |
| --- | ---: | ---: | ---: |
| `construct_hu` | 6.727 | 148,662 | 1,520 |
| `construct_three_levels` | 15.837 | 63,142 | 2,496 |
| `construct_nine_levels` | 58.297 | 17,153 | 6,688 |
| `fold_no_evaluation` | 21.308 | 46,932 | 3,576 |
| `showdown_hu_precomputed` | 34.694 | 28,824 | 4,624 |
| `showdown_hu_actual` | 213.095 | 4,693 | 4,960 |
| `showdown_nine_precomputed` | 242.495 | 4,124 | 13,824 |
| `showdown_nine_actual` | 1081.549 | 925 | 14,408 |
| `multiple_odd_chips_precomputed` | 50.696 | 19,725 | 5,560 |
| `validate_result` | 11.258 | 88,827 | 2,376 |
| `two_identical_calculations` | 68.785 | 14,538 | 5,592 |
| `public_projection` | 26.273 | 38,061 | 2,376 |
| `integrate_terminal_fold` | 123.491 | 8,098 | 4,600 |
| `integrate_river_precomputed` | 155.320 | 6,438 | 4,968 |
| `integrate_river_actual` | 339.551 | 2,945 | 5,304 |
| `betting_terminal_history_audit_only` | 37.756 | 26,486 | 3,336 |

Retaining100 HU settlement results traced **92,416** bytes incremental
allocations / **95,992** bytes peak, excluding prepared inputs. Results share
immutable participant/input values; this is not unrestricted tree memory or RSS.

Do not subtract independently timed medians and interpret that as a profiling result.
The separate accounting/precomputed/actual/integration/history-audit workloads show
different boundaries. Historical approximately95% evaluator bottleneck and
O(history) per betting audit / potentially quadratic path work remain in
[future candidates](future-optimizations.md). Full decision latency, sustained
training throughput and concurrency suitability remain unestablished. No optimization.

## Critical review and corrections

Targeted local source review examined layer boundaries, dead money versus eligibility,
refund accounting, per-pot winners/odd order, integer/max supply, evaluator injection,
source/result lifecycle, trusted origins and nested public/debug isolation. This is
not an external certification; independent validation refers to the separate oracle
and mathematical fixtures. Public observation contract cross-checks were strengthened
against manually inconsistent payouts/ledger entries or forged folded/missing-winner
exposure; regression cases exercise those guards. Test collection initially used the
strict parser to construct duplicate cards; the malformed evaluator fixture now
builds an intentionally invalid tuple directly. Initial odd-chip expected-seat
arithmetic in one test was corrected to match hand-derived clockwise ordering.

A confirmed new-contract review gap was the missing standalone chip-unit label.
Correction bd941aa carries validated labels through final/public ledgers, preserves
GameConfig units at integration and rejects context relabeling; six regressions.
All prior production modules remain byte-identical. No released betting correction,
provider update or unrelated refactoring was needed.

The initial benchmark attempt could not read sysctl hardware metadata in the sandbox;
that output was not retained as a measurement. The authorized final run read actual
hardware metadata and preserves raw timings/source hashes. Final artifacts identify
revision bd941aa plus per-file SHA256 and dirty evidence/docs status; source hashes
must match the final reviewed implementation rather than relabeling old results.

## Remaining gates and limitations

General 2–9-player settlement is accounting mathematics, not executable multiway
betting. No automatic streets, complete hand/deal/system-event replay, tournament,
rake, multiple runouts, strategy, learned behavior, CFR, training, API or interface.
Postflop origins and earlier refunds remain trusted/incomplete provenance. No claim
that structural consistency proves full legal reachability. Semantic evaluator
correctness is a provider obligation, independently tested but not reimplemented.
Absolute immutable ledger calculation has no persistence/external-bankroll application
API; future hand orchestration must handle hand identity and once-only application.
Large-tree memory, sustained throughput and concurrency remain future V0.3D/E gates.
Undecided project license and existing nonblocking Node.js action warnings remain.

All seven historical tags/releases and incremental commits/PRs/reports/ADRs/raw
artifacts remain preserved. Feature publication and final-head CI are authorized;
merge, version bump, tag and release need separate final approval. V0.3D is gated.
Total paid-service expenditure: **$0**.


## Change inventory

- `.github/workflows/ci.yml`
- `AGENTS.md`
- `CHANGELOG.md`
- `README.md`
- `docs/architecture.md`
- `docs/decisions/0006-settlement-accounting.md`
- `docs/game-rules-v1.md`
- `docs/roadmap.md`
- `docs/validation-v0.3c.md`
- `docs/benchmarks/v0.3c-bounded-validation.json`
- `docs/benchmarks/v0.3c-macos-python312.json`
- `scripts/benchmark_settlement.py`
- `scripts/validate_settlement.py`
- `scripts/smoke_distribution.py`
- `src/poker_pro_ai/core/settlement_types.py`
- `src/poker_pro_ai/core/settlement.py`
- `src/poker_pro_ai/core/settlement_integration.py`
- `tests/reference/settlement_chips.py`
- `tests/test_settlement.py`
- `tests/test_architecture.py`
