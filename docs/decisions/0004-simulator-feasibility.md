# ADR 0004 — Simulator boundary and feasibility recommendation

Historical pre-approval decision snapshot (superseded by the owner follow-up below).
Date: 2026-12-08. Status: **proposed adoption approach, awaiting owner review**.
V0.3A implements contracts/projection only. No production simulator is selected or
adopted. Rules: [nlhe-cash-v1](../game-rules-v1.md). Base: released v0.2.0.

## Evidence types and inspected implementation

Upstream [0.7.8 documentation](https://pokerkit.readthedocs.io/en/stable/simulation.html)
exposes NoLimitTexasHoldem, configurable stacks/blinds, automation, actions and
cash mode. Those are upstream capability descriptions, not PP validation claims.
The installed distribution is pinned 0.7.8, Python >=3.11, MIT, no declared runtime
dependencies; notices remain in THIRD_PARTY_NOTICES.md. PP license is undecided.

Direct inspection of installed `pokerkit/state.py` (hash in raw artifact):
`_setup` calls module-imported `random.shuffle`; `deck_cards`, hole cards, statuses,
operations and stacks are mutable and omniscient. `create_state` defaults to
TOURNAMENT; the prototype explicitly chooses CASH_GAME and default zero rake.
`_begin_betting` reverses blinds heads-up. `verify_completion_betting_or_raising_to`
validates a street-total-to amount; `check_or_call` selects check/call implicitly.
`_verify_completion_betting_or_raising`, acted-player indices and consecutive short
all-ins govern reopening. `collect_bets` returns unmatched excess. `pots` constructs
eligibility layers; `push_chips` assigns integer remainder to the first winning
upstream index. PP must map clockwise seats accordingly, not forward raw IDs.

`_produce_cards` and related reserved-card helpers can use further shuffled reserved
cards. Avoid random/unknown-card fallbacks, not just initial shuffle. There is no
injected private RNG or persistent immutable branch API in the inspected path.
`deepcopy` works on our bounded fixture, but this is not a guarantee of efficient
CFR branching or general serialization. Complete operation history must include
deals, not just PP's public betting events. Upstream state and repr MUST NOT reach
policies. No concurrency, thread-safety or arbitrary-state replay claim is made.

## Bounded experiment and independent expected outcomes

`scripts/simulator_feasibility.py` is isolated research, not imported by production.
It temporarily replaces `pokerkit.state.shuffle` with a no-op during construction;
all holes, burns and boards are explicit, single runout only. This scoped process-
global patch is **not suitable for a production concurrent adapter**. Initialization does not consume global RNG with that patch, but stronger full-
fixture auditing confirmed reserved-card helpers DO consume it even with explicit
cards. The research harness records this finding and restores ambient RNG at its
complete-hand/fixture boundary with getstate/setstate; this is not thread-safe
or an injected RNG solution. Replay means rebuilding
and replaying a fixed hand from explicit cards/actions, not resetting a seed or
serializing a production engine. Copy tests branch a dealt snapshot independently.

Independent hand arithmetic predicts: HU blinds [2,1], SB acts first preflop, BB
first postflop; raise-to 6 makes [2,6], next minimum 10; fold pays final [201,199];
royal-board tie restores [200,200]. Three stacks 50/100/200 produce pot layers
150 (0,1,2), 100 (1,2), return 100; AA/KK/TT on the recorded safe board settle
[150,100,100]. A 3-chip board tie with SB folded gives [9,11,10]. These fixtures
use hand-derived values and physical cards, not a second PokerKit result as oracle.

Short raise 10->14 after full increment 8 does not reopen an acted player;
10->18 reopens to minimum 26; cumulative 10->14->18 does likewise. A checked player
can raise after a short opening all-in 1 to 3 at BB=2. These selected behaviors pass.
A voluntary free fold in the odd-chip fixture produces the expected upstream
warning, explicitly captured; all other warnings remain errors under pytest.

**Confirmed mismatch against PP v1:** multiway blinds 1/2 with BB starting stack 1
and two other stacks 200: PokerKit asks the next player to call 1 and permits raise
to 3. PP specifies nominal bring-in 2 and minimum raise-to 4. The regression
records the observed difference as a feasibility gap, not an expected-success
adoption test or a claim that upstream violates every house convention. No upstream
patch or production workaround is introduced. A second independently derived five-player fixture confirms the multiple-odd-chip
convention mismatch: five contributions of 1, first two players fold, last three
tie on a royal board. PP expects [9,9,11,11,10]; PokerKit produces [9,9,12,10,10].
It gives both remainder chips to its first winner; PP distributes one to each of
the first two eligible winners. This is not fixable by seat rotation alone.

## Alternatives and recommendation

| Approach | Correctness / maintenance | Reproducibility / research cost |
| --- | --- | --- |
| A: PokerKit adapter | Reuses mature mechanics; finite fixtures insufficient; short-BB and remainder rules need gates; pinned update audits | Must control global RNG, translate indices/actions, copy public fields, measure branching; optional dependency isolated |
| B: Independent PP simulator | Full control and stdlib-only possibility; substantial new legality/reopening/payout bug surface | Private RNG and immutable design possible, but high validation cost; do not choose merely to avoid a dependency |
| C: PP contracts + gated PokerKit adapter | Keep PP observations/accounting/rules independent while reusing validated mechanics behind the port | Best bounded next trial; no silent private mutation or monkeypatch in production; fallback only for demonstrated gaps |

**Recommend C as the next reviewed investigation**, not immediate adoption. Keep the
existing evaluator adapter unchanged. Before V0.3B production integration, owner
must approve the approach and resolve nominal short-blind behavior, odd-chip
convention translation, RNG isolation (e.g. isolated worker versus reviewed upstream
extension), and state/history mapping. If these cannot be solved cleanly, compare
another provider or a narrowly justified independent engine with equivalent tests.
Never silently change PP rules to make an upstream fixture pass.

## Adoption gates and architectural risks

1. Review full action rights, short blinds, cumulative reopening, uncalled returns,
   all pot layers, multiple odd chips, invalid actions and chip conservation.
2. Preserve stable PP player/seat identity; HU PK index0=BB/index1=button, multiway
   index0=SB/index1=BB/indexlast=button. Rotate physical seating explicitly.
3. PP call/bet are incremental; PK check_or_call infers amount and
   complete_bet_or_raise_to takes street total. Validate stale revisions, amount
   equality and atomic failure; never let upstream silently reinterpret requests.
4. Validate private RNG/no shared globals, explicit deck consumption, exact replay,
   schema migration and snapshots before any production adoption.
5. Validate observations on all transitions, including showdown/mucking; no upstream
   mutable references, debug payloads, future cards or seed in policy inputs.
6. Measure tree branching memory, history growth, repeated information sets and
   batch simulation before CFR/self-play. Current bounded timings are not training
   throughput; historical ~95% evaluation bottleneck and full-latency uncertainty
   remain. Existing equity consumes one common pot and cannot value side pots.

The proposed `Simulator` protocol is privileged orchestration only. It takes an
explicit deck, returns immutable snapshots, and describes future legal actions /
revision-checked transitions. It is not a strategy API. State contains no duplicated
pot total or writable all-in status. Contributions are net escrow; payout ledger,
per-player last-action/reopening metadata, round-closure tracking and system events
will need reviewed additions in later schemas. Do not reconstruct legality from a
snapshot or imply the current public action history is a complete replay log.

Measurements and limitations: [validation report](../validation-v0.3a.md),
[raw artifact](../benchmarks/v0.3a-macos-python312.json). No paid service was used.


## Owner-review approval follow-up — V0.3A publication

The gated hybrid approach is **approved for further investigation, not production
adoption**. This supersedes the earlier awaiting-review status, preserving the
original evidence and recommendation. PP retains ownership of game rules, typed
contracts, observation boundaries, accounting semantics and reproducibility.
PokerKit remains approved for hand evaluation only.

Any future production simulator adoption requires independently validated resolution
of nominal short-BB bring-in, multiple odd-chip allocation, global RNG/concurrency
safety, stable seat/player mapping, action amount translation, state/history mapping,
atomic invalid-action rejection, hidden-information isolation, deterministic replay,
and future training/branching suitability. These gates are not waived by publication.
Never silently change PP rules to match upstream, or introduce production monkey-
patching/global RNG save-restore as a purported concurrency-safe solution. If a clean
adapter cannot satisfy the gates, investigate another provider or a narrowly justified
independent simulator. No implementation of these resolutions is authorized during
this release phase. See [V0.3B prerequisites](../roadmap.md).

Approved head 178298fa1d27049b263d601092617290dd6d8886 merged through
[PR #9](https://github.com/MichelHabre/Poker-Pro-AI/pull/9) as
c0378bfb2b77c186245e6fb6a92b401f0a11466b, preserving all six commits. A separately
validated release-preparation PR aligns metadata/documentation only. The
[official prerelease](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.3.0-alpha.1)
records final commit, PRs and main/tag CI. V0.3B remains unauthorized.
