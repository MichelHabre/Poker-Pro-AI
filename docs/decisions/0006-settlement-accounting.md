# ADR 0006 — Integer settlement and explicit exposure boundary

Status: approved by the project owner for V0.3C publication. Approved PR #13
head 35ea336 merged as 9a48ffd, preserving six incremental commits. Base alpha.2 887b182. Rules remain nlhe-cash-v1; ADRs 0004/0005 and their mismatch evidence remain.

## Specification before implementation

For each participant i, starting S_i, remaining R_i, net committed C_i satisfy
R_i+C_i=S_i. Previously returned unmatched chips U_i are already in R_i and not
in C_i. Recorded gross wagers are C_i+U_i **only for the covered provenance**;
imported postflop origins do not supply a complete earlier-street refund ledger.
Never infer complete gross historical wagers from net chips. Refund provenance has
an explicit completeness flag. Gross wagers can exceed starting stacks through
returns and re-wagers; they are not chip supply or newly distributable escrow.

Sort distinct positive C_i as c_1<...<c_k, c_0=0. Layer j has contributors
{ i : C_i >= c_j }, amount (c_j-c_(j-1))*count(contributors), eligibility those
contributors not folded. Single-contributor layers are new refunds N_i. Others
are contested pots; empty eligibility is invalid, never silently redistributed.
Abstract input consistency is not proof of legally reachable betting history.
Zero contributors are permitted; never manufacture zero-value/empty pots.

Per pot, determine maximal HandValue among eligible players and all tied winners.
For P chips and n winners, award P//n each, then one chip each to the first P%n
winning seats clockwise strictly after button, wrapping; restart for each pot.
All comparisons use the existing evaluator protocol and category/kicker ordering.
Cache each required player's evaluated result within a settlement. Check structural
value/representative-card contracts; evaluator semantic correctness remains the
port's responsibility, backed by retained independent/exhaustive validation.
No duplicate evaluator and no PokerKit types/imports in core.

New ledger: F_i=R_i+N_i+A_i, hand profit F_i-S_i. Enforce exactly:
sum(pots)+sum(new refunds)=sum(C_i), sum(per-pot payouts)=pot amount,
sum(F_i)=sum(S_i), sum(profit)=0. All financial arithmetic is integer and aggregate
supply <=2^63-1; no floats/rake/estimated equity as payouts.

## Contracts, lifecycle and exposure

Separate settlement schema 1 composes typed identities from game schema 1 and
accepts betting schema 2 via a terminal-only heads-up integration function. It does
not replace or mutate either snapshot. It returns final **absolute balances**, never
an additive apply-payout operation; it cannot be passed back as a BettingState.
Repeated calculation is pure/idempotent. Future orchestration must retain a unique
hand identity/application record before implementing mutable external bankrolls.
Current scope has no mutable payout application or external bankroll API.

Integration validates closed terminal-awaiting-settlement states, distinguishes
last-player termination from completed river showdown, preserves per-street
ChipReturn events and credits only newly constructed unmatched layers. Postflop
origin trust and incomplete cross-street provenance remain explicit.

Fold settlement needs no board/evaluator/exposure. Showdown needs a complete valid
board and private cards, internally; winning hands for any contested pot are exposed
as the deterministic minimum required to justify awards, plus already legitimately
exposed nonfolded hands. Other losing/unrevealed hands remain private. This clarifies
existing required winning-hand exposure, not a voluntary-mucking or action-order
behavioral rule. Privileged rank evidence is repr-redacted. Public payout projection
contains selected financial records, board and only exposed hands, no private state,
loser ranks, deck, burns, seed, evaluator object or debug errors. Generic serialization
of privileged inputs/results is never a policy projection.

No multiway betting, automatic streets, full replay, tournament/rake/multiple runouts,
strategy or optimization. Approved prerelease alpha.3 uses Python 0.3.0a3. V0.3D remains gated.


## Review clarification — chip-unit compatibility

Final ledgers and public payout observations carry a validated chip-unit label.
The integration boundary preserves GameConfig.chip_unit and rejects relabeling a
settled result to another unit. Six regression cases cover invalid labels and
custom-unit propagation; no released production module required correction.


## Final approval record

PP owns contribution layers, eligibility, refunds, winner determination and integer
payout distribution. HandEvaluator remains the port; PokerKit stays optional for
hand evaluation/research comparisons only. General settlement supports 2–9 players;
executable betting integration remains exactly two-seat and terminal-only.
Settlement schema 1 composes game schema 1 and betting schema 2. Final absolute
balances remain separate from pre-settlement snapshots; prior returns are provenance
only, never credited twice. Pure immutable calculation is not an additive bankroll
command. Rules stay nlhe-cash-v1: odd chips go one each to distinct tied winners
clockwise strictly after the button, independently restarted for each pot.
Showdown exposes winners and legitimate prior exposures; other private information
remains isolated. Fold reveals nothing additional and requires no evaluation.
Imported postflop origins remain trusted. Complete hand identity and cross-street
refund provenance remain future orchestration requirements. Preserve ADRs 0004/0005.

Internal Python evaluator exception context can remain despite suppressed displayed
chaining. Future policy boundaries must project safe selected error records, never
raw privileged exceptions/chains; no error-boundary production change occurs here.
