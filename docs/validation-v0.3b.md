# V0.3B — Simulator Architecture Resolution & Betting Mechanics

Date: 2026-12-08. Status: authorized implementation, local validation and PR
publication only; not merged/released. Branch `feature/v0.3b-betting-mechanics`.
Base: validated alpha.1 commit `6b850658c28992ad8be96e0b309d22f4815f5da3`.
Package stays **0.3.0a1**; intended after final approval: v0.3.0-alpha.2 /0.3.0a2.
No V0.3C, complete simulator, strategic action selection or training.

## Provider decision and applicable adoption concerns

The bounded final investigation inspected installed pinned PokerKit 0.7.8 public
factory/game call and actual State initialization/raise/payout source, reran the
independently derived ADR0004 fixtures and recorded source hash/signature/metadata.
The stable documentation access attempt failed; no unseen documentation behavior
was assumed. [Raw audit](benchmarks/v0.3b-provider-investigation.json) and
[ADR0005](decisions/0005-betting-engine.md) distinguish source evidence from claims.

A clean supported adapter was not established: factory has no injected RNG;
initialization and reserved helpers consume global RNG; posted max drives raise
minimum; integer remainder goes entirely to the first winner. Public divmod hook
cannot select multiple recipient winners. No private mutation, lifecycle override,
production monkeypatch or ambient RNG save/restore is used to hide these gaps.

Selected **owner-authorized fallback B**: PP-owned narrow heads-up betting engine,
with existing optional PokerKit hand evaluation/research comparison retained (a
clearly separated narrow hybrid, not its complete simulator). This adds validation
burden; it is justified by demonstrated rule/RNG/boundary gaps, not dependency dislike.

| V0.3A concern | V0.3B disposition |
| --- | --- |
| Nominal short BB | PP scalar target preserves BB with two funded contestants; independent multiway rule fixture expects call2/min raise4. HU one-funded-player path only responds to actual opposing chips. No multiway runtime. |
| Multiple odd chips | Preserve fixture PP[9,9,11,11,10] vs PK[9,9,12,10,10]; design separate quotient/remainder one-chip clockwise allocation per pot for V0.3C. No settlement implemented. |
| Private RNG/concurrency | Production betting has no RNG; caller supplies immutable explicit deck, typically caller-owned Deck.remaining. Pure shared-input thread tests pass; no complete concurrency orchestration claim. |
| Stable mapping / amounts | PP player/seat order retained for both HU buttons; exact incremental call/bet, total-street-to raise. PK mapping exists only in research comparisons. |
| Immutable snapshots / atomic rejection | Frozen schema-2 envelope and shared schema-1 values; accepted action produces a new state, rejection fixed code/no hidden payload; parent/sibling invariants tested. |
| Hidden information | Existing safe projection plus public rights/refunds/actor legal bounds only; no snapshot/origin/deck/burn/seed references. Legal actions independent of hidden cards. |
| Replay / branching | Current-street deterministic action replay and shared immutable branches validated. Full deal/system-event replay, serialization, large trees and training suitability remain V0.3D/E. |

PokerKit remains evaluator/comparator only. Full production adoption still needs
separate final approval and all unresolved complete-simulator gates. No new provider,
paid service, license selection or dependency pin change.

## Runtime scope and schema

Exactly two occupied seats, standard `nlhe-cash-v1`, cash, integer stacks/blinds,
zero rake, no antes/straddles/tournament variants. Default100BB. 2–9-seat GameConfig
continues to be structural; initialize/open_round explicitly reject multiway runtime.

New `betting_rules`, `betting_state`, `betting` modules use standard library/core
only. `BettingState(schema_version=2)` composes unchanged schema-1 SimulatorState,
TableState, cards/actions/configuration. No old mathematical or V0.3A core module is
modified. RoundInfo contains per-player WagerMark(kind, street_to), last full raise
increment and a response queue. Highest wager/nominal bring-in, actor and completion
are derived/cross-checked. No mutable duplicate financial state.

`initialize(config, deck_tuple)` validates all52 cards, posts min(stack,blind) at
correct HU seats, deals one card clockwise from left of button twice, then chooses
initial actor/metadata. Deck ordering, all private cards and optional snapshot seed
remain privileged. Engine never shuffles, seeds or saves/restores RNG. Caller-owned
Deck may use its existing local seeded RNG before initialization.

`open_round` is an **explicit trusted origin boundary**: preflop exact initial blind
postings; postflop two live unrevealed players, equal normalized prior contributions,
zero street contributions, no actor/current-round actions, valid cards/burns. It
does not prove prior hand/deal history. It consumes no cards and does not orchestrate
streets. Test/research explicit-deal helpers are not production automatic progression.

Every BettingState validates the current street from its immutable public origin:
legal actor/action, contribution, action-time all-in event, revision/history, rights,
response obligations, refunds and resulting table must agree. This is current-street
reachability from the declared origin, not whole-hand historical certification.
Changing legitimate hidden cards does not change public legality or observations.

## Betting semantics and invariants

- Fold/check unpriced; call one exact positive additional amount capped by stack;
  bet additional, raise total current-street-to. No ALL_IN action. Inclusive compact
  bounds, not integer bet-size abstraction or strategic optimization.
- Highest contestable target uses actual max and nominal preflop BB where two funded
  live players can respond. Only real calls remain versus an all-in opponent; no
  meaningless further check/bet/raise. Zero-price call must be check.
- Full raise delta is new target minus previous target, not actor's increment.
  2->10 changes full increment to8, next min18. Short all-ins preserve that increment.
  Previously wagered players reopen only when cumulative increase since their own
  last action reaches a full increment; checked/unacted players retain rights.
- Response queue prevents closure from equality alone. Blinds do not count as action;
  after a limp BB must get its option. Folded/all-in players never act.
- Closing normalizes HU unmatched street excess against the other player's street
  commitment, including dead folded money. ChipReturn(player,round,amount,revision)
  is explicit refund provenance, not winnings. BlindPosting records nominal/actual
  initial amounts. A later refund does not rewrite an action-time all-in event.
- For each player, stack+net total contribution equals starting stack. Street<=total;
  sum(stacks)+escrow=initial supply, no negatives, exact integer units. Closed rounds
  have no actor. Earlier streets await external advance/runout; fold/closed river
  is terminal **awaiting settlement**, never an award or side-pot calculation.
- Atomic errors: invalid request/context, stale revision, wrong actor, closed round,
  illegal action kind/amount, revision budget. Original state remains unchanged.
  MAX_CHIPS revision exhaustion explicitly halts with REVISION_LIMIT, not fake closure.

Rules-v1 clarifications are appended without changing identifier/original conventions.
Neither accepting a structural snapshot nor exposing an immutable action is by itself
proof of executable legality: schema-2 validated per-street context supplies that.

## Independent validation and coverage

Retain all449 baseline normal tests and the unchanged slow mathematical test.
**529 normal tests** include 80 new checks across independent examples, guards,
parameterized inputs, tree/property runs and differential agreement cases.

Independent `tests/reference/betting_ledger.py` imports no production betting or
PokerKit. It accounts for action spending and unmatched returns in integers;
hand-derived reopening cases cover 10->14 (closed), cumulative14->18 (reopens
prior10 but not prior14), short opening1 atBB2 (checked player can raise-to3) and
nominal short-BB call2/minraise4. These multiway examples test scalar rule formulas,
not an executable multiway game.

Examples verify both buttons, exact initial deal, normal/short blinds, no-decision
postings, BB option, postflop order/check-check/bet-call, full/short raises/calls,
refunds after fold/capped call, historical all-in flags, terminal escrow, malformed
units/decks/origins/metadata, stale revision, immutable branches, hidden cards/burns/
seed equivalence and actor-only legal views. Twelve threaded pure calls from one
immutable root produce identical states without changing global RNG. That is a
bounded local test, not full concurrent training integration.

Eight PokerKit differential cases use both HU button mappings and four intended-
agreement preflop sequences; compare actor, actual stacks/contributions, calls and
raise bounds. No independent correctness assertion relies solely on PokerKit.
Known short-BB/odd-chip disagreements remain preserved in the separate provider
artifact and earlier fixtures. Tests' research construction patch is not production.

### Bounded exhaustive and randomized properties

[Raw search evidence](benchmarks/v0.3b-bounded-validation.json), command:
`python -m scripts.validate_betting --max-stack 5`.

- Starting stacks1..5 each; blinds1/2,2/2,1/3; both button positions:150 configurations.
- Preflop and manually prepared passive-flop roots:300 roots, **1,448 nodes**,
  **1,148 accepted edges**, **12,234 rejected requests**,994 closed leaves, maxdepth4.
- Enumerate fold/check and every positive call/bet/raise amount from1 through total
  initial chips+1 at every nonclosed node: all advertised positive amounts fall in
  that scan; outside bounds must reject. Input hash is unchanged on each request;
  all accepted states validate and siblings preserve their parent.
- Independent ledger verifies stacks/street/total/refunds; separate HU criterion
  checks closure (last live, no real all-in response, or both acted and matched),
  rather than trusting the production pending queue. Every bounded path terminates.
- Seeds0..19,10 roots/seed:200 randomized roots with stacks2..100,382 accepted edges,
  maxdepth6; preflop or prepared flop, uniformly selected legal descriptor then
  integer amount inside its bounds. Each step checks independent accounting,
  actor/conservation, stale rejection and immutable parent. Global RNG unchanged.
- Normal CI runs the smaller stack1..3 search (54 configurations/108 roots) plus
  the same seeded property test; larger exact results are preserved raw evidence.

This is finite **heads-up street** search, not exhaustive NLHE, all stacks, all
boards, all multiway rights or full game-tree coverage. Sampling does not validate
opponent behavior or strategic strength.

## Executed checks

Local macOS15.7.3 arm64, CPython3.12.16, pytest8.4.2/mypy1.18.2, PokerKit0.7.8:
**529 normal tests passed**, one slow deselected,10.17s; retained slow test: **one passed**,529 normal deselected,24.07s. It checks all **2,598,960** five-card hands, exact
category/full comparison keys and complete ordering of **7,462** values. Earlier
independent sampled seven-card, equity and EV references remain unchanged.
Strict mypy:22 production modules/11 scripts. Dependency consistency and isolated core imports passed. Fresh core-only and
optional-PokerKit installed-wheel smoke checks both passed at metadata0.3.0a1,
including initialization, legal actions, fold/refund closure and schema-2 projection. Final-head remote
3.11/3.12/3.13 links/results belong to the PR follow-up; no older green run substitutes.

```sh
python -m pytest
python -m pytest -m slow -s
python -m mypy
python -m mypy scripts/*.py
python -m pip check
python -m scripts.validate_betting --max-stack 5
python -m scripts.benchmark_betting
```

## Measured workload and memory methodology

[Raw M4 Max measurements](benchmarks/v0.3b-macos-python312.json):36GiB,
macOS15.7.3 arm64, CPython3.12.16; deck seed20261208, 200-chip stacks/blinds1/2.
Source revision3c8af32 plus per-file SHA256, dirty status for unpublished evidence,
no concurrent test workload.20 warmups, five300-operation batches, median batch
means. Default GC, discarded results; all normal validation/audit costs included.
Prepared deck/input states excluded except named init/sequence; take() builds
requests/results inside timing. No cold-start, percentiles, concurrency or training
throughput. Reciprocal mean is descriptive operations/s, not sustained load.
Separate50-operation traced peak samples are not RSS/whole-tree byte bounds.

| Workload | µs/op median | ops/s | Traced peak bytes |
| --- | ---: | ---: | ---: |
| `initialize_explicit_deck` | 68.573 | 14,583 | 5,368 |
| `legal_actions_initial` | 24.014 | 41,643 | 3,336 |
| `valid_call_additional_one` | 80.034 | 12,495 | 5,008 |
| `invalid_call_amount_rejection` | 25.242 | 39,617 | 3,376 |
| `close_round_bb_check` | 97.400 | 10,267 | 5,072 |
| `close_fold_and_return_eight` | 107.386 | 9,312 | 5,376 |
| `observation_after_raise` | 49.171 | 20,337 | 3,472 |
| `two_immutable_sibling_branches` | 165.877 | 6,029 | 6,000 |
| `initialize_and_four_action_round` | 525.217 | 1,904 | 7,952 |
| `legal_actions_history_2` | 42.057 | 23,777 | 3,336 |
| `branch_raise_history_2` | 119.083 | 8,398 | 5,064 |
| `legal_actions_history_10` | 112.287 | 8,906 | 3,336 |
| `branch_raise_history_10` | 260.987 | 3,832 | 5,064 |
| `legal_actions_history_50` | 449.666 | 2,224 | 3,336 |
| `branch_raise_history_50` | 951.253 | 1,051 | 5,512 |
| `legal_actions_history_90` | 799.418 | 1,251 | 3,336 |
| `branch_raise_history_90` | 1,638.644 | 610 | 5,832 |

Retaining100 sibling branches from a prepared history0 parent traced79,240 bytes
retained/83,248 peak; history50 parent119,416 retained/123,472 peak. Existing parent
storage is outside tracing; all branches share private hands/deck and immutable
origin. This is incremental local Python allocation, not process RSS or total tree
size. Audit replay scales with street history; repeated long-path auditing and tuple
append can cost quadratically across the path. No premature optimization is hidden.

No speed ratio to PokerKit is offered: its mutable transitions exclude PP's immutable
snapshot/complete audit boundary, while old full-hand timings include evaluation/
settlement missing here. Correctness comparisons use compatible work instead.
Historical ~95% hand-evaluator bottleneck remains an earlier equity profile; this
betting study does not reprofile it. **Full decision latency and sustained training
throughput remain unestablished**.

## Critical review, changes and remaining gates

Reviewed amount conventions, nominal/actual target, all-in responses, per-player
rights, BB option, current-street closure, refunds, origin trust, hidden observations,
unit/revision bounds and reference independence. Strengthened coverage by adding an
independent HU closure criterion to the bounded-search ledger (avoids relying only
on the production completion flag), large-chip/revision boundaries, metadata/history
tampering and actor-only/hidden-burn projections. These were coverage improvements;
no confirmed remaining production betting defect was found in this scoped review.
Review also replaced a conditional test path with an explicit no-raise assertion
against an all-in player and added fresh-initialization request replay (including a
refund) and a capped short-call regression. Typing issues in the new research harness
were corrected before recording results.
No mathematical production algorithm or previous contract/report was changed.

Remaining: heads-up only, trusted caller postflop origin, no whole-hand reachability,
complete automatic dealing, system-event replay serialization, side-pot construction,
winner selection or payout settlement. Current-street refund provenance is not a
complete cross-street system ledger; future orchestration must retain these events.
No strategic policy, behavioral model, CFR, training, API or interface. General
large-tree/history memory and concurrency integration need V0.3D/E validation;
current per-call audit cost is a known scaling limitation. Project license undecided;
existing nonblocking Node.js Actions deprecation warnings remain.

Production PokerKit simulator adoption remains unapproved; fallback B is the
implemented architecture under this milestone's explicit authorization. Review
architecture and scope before merge/release. Intended alpha.2 needs final approval;
V0.3C and all later stages remain unauthorized. All historical tags/releases,
commits, ADRs, formal rule text, reports, references and raw artifacts are preserved.
Total paid-service expenditure: **$0**.


## Change inventory

- `AGENTS.md`
- `CHANGELOG.md`
- `README.md`
- `docs/architecture.md`
- `docs/benchmarks/v0.3b-bounded-validation.json`
- `docs/benchmarks/v0.3b-macos-python312.json`
- `docs/benchmarks/v0.3b-provider-investigation.json`
- `docs/decisions/0005-betting-engine.md`
- `docs/game-rules-v1.md`
- `docs/roadmap.md`
- `docs/validation-v0.3b.md`
- `scripts/benchmark_betting.py`
- `scripts/investigate_betting_provider.py`
- `scripts/smoke_distribution.py`
- `scripts/validate_betting.py`
- `src/poker_pro_ai/core/betting.py`
- `src/poker_pro_ai/core/betting_rules.py`
- `src/poker_pro_ai/core/betting_state.py`
- `tests/reference/betting_ledger.py`
- `tests/test_architecture.py`
- `tests/test_betting.py`
- `tests/test_betting_search.py`
