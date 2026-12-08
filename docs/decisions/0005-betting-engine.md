# ADR 0005 — PP-owned heads-up betting transitions

Date: 2026-12-08. Status: approved by the project owner for V0.3B heads-up betting.
Final approval covers PR #11 head cd73c49; merge acf2e33 preserves five commits. Preserve
[nlhe-cash-v1](../game-rules-v1.md) and all ADR 0004 evidence.

## Bounded final investigation, before production implementation

Inspected pinned installed PokerKit 0.7.8 factory, game __call__, State._setup,
minimum raise property and push_chips; reran existing independent fixtures via the
research harness. [Raw audit](../benchmarks/v0.3b-provider-investigation.json) records
metadata, source SHA256, signatures and outcomes. The stable documentation URL
was unavailable through the browser on this access attempt (2026-12-08); decisions
rely on actual pinned source, not an inferred documentation update.

The supported NLHE factory has no private RNG parameter and constructs State
directly; initialization shuffles globally. Minimum raise depends on max posted
bets, reproducing PP's nominal-short-BB disagreement. The divmod hook controls
quotient/remainder, not recipient iteration: push_chips gives the whole remainder
to its first winner. Seat rotation cannot distribute two chips among two winners.
Changing private upstream fields, overriding private lifecycle, monkeypatching or
ambient RNG save/restore is excluded in production. A worker process might isolate
globals, but does not resolve rule/accounting hooks and adds IPC/branching overhead;
it is not a clean adoption of the required current boundary.

| Option | Decision and tradeoff |
| --- | --- |
| A: supported PokerKit simulator adapter | Not adopted. Finite source/fixture evidence leaves rule and RNG gates unmet; no clean reviewed supported solution established in this bounded investigation. |
| B: independent PP betting engine | Selected under the owner's explicit fallback authorization. Small heads-up, per-street pure transition boundary; new correctness burden addressed with independent ledgers, fixtures, small-stack search and differential agreement cases. |
| C: narrow hybrid | Retain existing optional PokerKit hand evaluator and research comparisons; PP owns betting rules/state/legality. No overlapping mutable authoritative state or production full simulator adapter. |

This is evidence-based scope reduction, not avoiding a dependency. No search for
private workarounds or new provider dependency. The existing core/evaluator/math
modules remain untouched. Production simulator adoption of PokerKit still requires
separate final approval; B does not purport to satisfy all its gates.

## Boundary and schema plan

A version-2 BettingState composes the existing version-1 SimulatorState rather than
changing its card, snapshot or observation semantics. New public per-round metadata
records pending response obligations, last full increment and per-player last action/
reopening level. Historical origin and explicit return events support integer
accounting audit; they are not payouts. Only two occupied seats execute. General
pure betting-right formulas may be exercised with multiway rule fixtures without
exposing multiway runtime. Arbitrary structural snapshots do not prove reachability.

Initialize from a full immutable caller deck (typically Deck.remaining), post blinds
and deal clockwise one card at a time. No RNG in the betting engine. Subsequent
streets may be opened explicitly from a caller-prepared validated snapshot; the
engine does not burn/deal/automatically orchestrate or serialize full replay.
Local immutable transition replay/branching is validated, not whole-hand readiness.

Reopening uses each player's last wager level and current full increment; checked/
unacted players retain rights. A preflop nominal BB applies where two funded players
can contest it. With only one funded player, only a real outstanding call remains;
no artificial call-refund decision or raise against an all-in opponent. Matched
blinds do not erase the BB option. Close only after obligations are discharged,
then return unmatched street excess including folded contributions as the comparison
baseline. Returns are explicit public accounting provenance, not winnings.

For multiple odd chips the V0.3C design is quotient to each tied eligible winner,
then one remainder chip per eligible winner clockwise after button, independently
for each pot. Preserve ADR 0004's five-chip/three-winner fixture. No production pot
construction, winner selection or settlement in V0.3B.

## Remaining gates

Complete hand/deal/system-event replay, side-pot settlement, multiway executable
rights/closure, concurrency integration, arbitrary tree/history memory growth and
training readiness remain later work. No claims that local immutable branching or
fixed action replay satisfy V0.3D/E. No action strategy, CFR, training or paid service.


## Final approval record — V0.3B publication

The owner approved PP ownership of betting rules, legal-action generation, immutable
transitions, accounting and observations. Selection follows the bounded failure to
establish a clean supported PokerKit adapter meeting PP rule/RNG requirements; it
is not production adoption of PokerKit's complete simulator. The existing optional
PokerKit hand evaluator is unchanged; simulator comparisons remain research-only.
Exactly two occupied seats execute. Multiway scalar fixtures and 2–9-seat config
contracts do not establish multiway runtime. Rules remain nlhe-cash-v1; schema-2
betting state composes schema-1 physical snapshots. Imported postflop origins remain
trusted for previous hand/deal provenance. Complete settlement, hand orchestration
and replay remain separate milestones. All ADR 0004 findings remain preserved.
