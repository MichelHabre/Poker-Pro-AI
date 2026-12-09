# PP rules v1 — standard cash No-Limit Texas Hold'em

Date/access date: 2026-12-08. Identifier: `nlhe-cash-v1`. Status: written simulator
specification for V0.3A, not a claim that betting/settlement is implemented. A
behavioral change requires a new rules identifier and reviewed migration.

## Research envelope and conventions

Single standard 52-card deck, one board, 2–9 occupied clockwise contiguous seats,
positive initial stacks, integer indivisible chips, no rake. Heads-up implementation
and validation comes first; accepting nine seats in a contract does not execute a
nine-player game. Default SB=1, BB=2, stack=200 per player (100 BB). Positive stacks
below a blind are representable, including configurations exposing feasibility gaps.
Each stack and the total table supply must be at most 2^63−1 chips. The bound is a
PP resource/interchange convention, not a poker rule. Blind sizes are fixed for a
hand, with 0 < SB <= BB. The chip-unit string is a label, not currency conversion.

No antes, straddles, missed blinds, dead-button situations, empty seats, rebuy within
a hand, multiple runouts, insurance, tournament levels or live dealer corrections.
The configured button is authoritative for this hand. Future consecutive hands move
it one occupied seat clockwise; eliminated/seated players require a separate table
policy. No arbitrary casino rulebook is imported wholesale.

## Deal, position and phases

Heads-up: button posts SB, opponent posts BB; BB receives the first hole card.
Multiway: SB is first clockwise after button, BB next. Deal one private card at a
time clockwise starting left of the button, twice. Each seat therefore has exactly
two cards. An explicit deck's first card is next; all 52 physical cards partition
holes, board, burns and undealt sequence. Do not use unknown-card placeholders.

Preflop follows hole dealing; board is empty. First eligible actor is clockwise
from BB (the button/SB heads-up). After preflop collect/normalize commitments,
burn one and deal three flop cards. Turn and river each burn one then deal one.
Postflop first eligible actor is clockwise after button (BB heads-up). Skip folded
and all-in players. Board lengths are 0/3/4/5. When no further decisions are possible,
complete a single runout for live hands; do not solicit meaningless self-bets.
A street can temporarily have no actor while dealing/advancing; that is distinct
from the hand ending. V0.3A snapshots begin after complete hole dealing; they do
not encode half-dealt boards or initial posting intermediate states.

## Wagers and action semantics

PP actions are exact typed requests, without verbal ambiguity, string bets,
overchip heuristics or rounding. Fold gives up eligibility; in-turn voluntary free
folds are permitted by this specification but need not be advertised by future
legal-action generators. An already all-in player cannot fold. Check contributes
zero and requires no outstanding call. Call explicitly contributes the additional
amount owed, limited by the remaining stack. A zero-cost call is represented as
check. Bet explicitly contributes an additional amount on an unopened street.
Raise explicitly sets a **total current-street contribution**, not an increment:
with 2 already committed, raise-to 10 contributes 8. Prior streets are excluded.

An action that exhausts the remaining stack is all-in; there is no duplicate
ALL_IN request type. The future engine derives it after a call, bet or raise.
Never exceed the player's stack. An opening full bet is at least BB. Initial
preflop nominal bring-in remains BB even if its poster is short: with blinds 1/2,
short BB=1 and two other funded players, the next player owes 2 and minimum full
raise-to is 4. This is an explicit PP rule and an adapter adoption gate.

A full raise increment is at least the last full bet/raise increment on this street,
initially BB. Example: 2 -> 10 is increment 8; next minimum is 18. A short all-in
may fall below that minimum; it does not lower the full increment. A player who
already wagered cannot re-raise unless facing at least a full increment since their
last action; cumulative short all-ins can supply it. Unacted players retain their
raise right. Checking before a short opening bet does not remove the right to
raise: opening all-in 1 against BB=2 can be raised to 3. Later implementations
must track per-player reopening rights, not just a street-wide boolean. No cap
on the number of full raises. Finish a betting round once all eligible responses
are complete, not merely because contributions happen to be equal.

## Escrow, eligibility and completion

Normalize unmatched excess back to its owner; it is neither winnings nor an
eligible contested pot. Folded contributions remain dead money. Each contribution
layer uses its distinct positive cap interval times the number of contributing
players; only nonfolded contributors reaching that cap are eligible. Resolve each
main/side pot separately. Unmatched single-player layers are returned, not contested.
For contributions 50/100/200, return 100 to the last player, main pot=150 (three
eligible), side=100 (last two eligible). This derivation does not use an evaluator.

If one live player remains, terminate without disclosing cards or completing a
board. Otherwise complete the river and evaluate the best five of seven using the
existing HandEvaluator port; suits do not break tied hand values. Split each pot
among its tied eligible winners in integer units. PP odd-chip convention: distribute
remainders one chip at a time clockwise from the button, among tied winners. This
choice is fixed by rules v1; other houses may choose differently. Mandatory exposure
is limited to nonfolded hands required for a showdown award; V0.3A permits partial
exposure snapshots at terminal showdown, but no voluntary early exposure. Folded
hands stay private. No showdown award can be claimed with an unexposed hand.

Conservation: sum(remaining stacks)+sum(committed escrow)=initial supply before
settlement; afterward final stacks sum to initial supply. Per-player pre-settlement
stack+net contribution equals starting stack. Returns reduce net contributions;
awards require a later settlement ledger. **V0.3A terminal snapshots await settlement**;
there is no payout algorithm, pot object or terminal final-stack claim yet.

## Source basis and applicability

These are PP's explicitly selected offline research rules, not an implementation
of tournament administration. Authoritative references accessed 2026-12-08:

- [PokerStars Hold'em rules](https://www.pokerstars.com/poker/games/texas-holdem/)
  and [general poker rules](https://www.pokerstars.com/poker/games/rules/): standard
  deal, streets, position, wager vocabulary and best-five showdown background.
  Its [card room rules](https://www.pokerstars.com/poker/card-rules/) describe that
  operator's conventions, not universally binding software behavior.
- [Poker TDA 2026 v1.1, September 21](https://www.pokertda.com/view-poker-tda-rules/):
  rules 36-C (heads-up position), 45 (full raise), 49 (reopening), 21 (odd chips)
  and 23 (separate side pots) provide specifically selected comparisons. TDA is a
  tournament authority; PP adopts these isolated mechanical conventions for its
  cash research model, not tournament penalties, levels or floor discretion.
  The current edition uses rule 49, unlike rule 47 in 2024 references.
- [PokerKit stable 0.7.8 simulation documentation](https://pokerkit.readthedocs.io/en/stable/simulation.html)
  describes upstream machinery, not independent normative proof. Installed source
  and measured fixtures are recorded in [ADR 0004](decisions/0004-simulator-feasibility.md).

No proprietary rule text, paper or dataset is copied into the repository. Ambiguous
future live-game situations are out of scope, never silently repaired by a policy.

## V0.3B executable-boundary clarifications (same rules identifier)

These clarify the already specified rules, not a behavioral change to nlhe-cash-v1:

- Nominal preflop bring-in is a contestable wager level, not imaginary chips. When
  two or more live funded players can contest it, retain BB despite a short poster.
  In heads-up with one player already all-in, the sole funded player responds only
  to real outstanding opposing chips; do not force an artificial nominal call and
  refund or offer a meaningless raise/check. Return unmatched excess when closing.
- Posting a blind is not a voluntary action. Equal commitments do not discharge
  either player's initial response obligation; BB retains its option after a limp.
- A full increment is measured from the prior highest contestable wager, not the
  raiser's prior contribution. Short all-ins retain the previous full increment.
  Unacted/checked players have rights; prior wagerers need the cumulative full
  increment since their own last action. These general formulas are independently
  tested with multiway fixtures; V0.3B runtime still accepts exactly two seats.
- Free folds are permitted in-turn as already specified; the current generator
  advertises them alongside check. A caller must supply the exact capped additional
  amount; a zero-cost call must be check. No separate all-in request is introduced.
- At close, normalize unmatched **street** contributions against the other player's
  contribution (including folded dead chips). Emit an explicit refund with the
  action revision; never treat it as winnings. Original all-in action events record
  exhaustion at action time even if subsequent normalization restores a stack.
- Terminal fold and closed-river snapshots await settlement with committed escrow.
  Earlier all-in/closed streets await external runout/advance, not premature showdown.
  Production street dealing and final payouts remain outside V0.3B.

A caller-prepared postflop origin is an explicit trusted boundary with two live
players, normalized equal prior totals, zero current-street contributions and valid
cards/burns. It does not establish previous hand/deal reachability. Schema-2 betting
replay audits the current street only; it is not full hand replay serialization.

## V0.3C settlement/exposure clarifications (same rules identifier)

Settlement partitions **net** total contributions, not gross historical wagers.
Earlier unmatched returns are already in remaining stacks and excluded from escrow;
retain their provenance without crediting them again. Newly unmatched single-player
layers are separate refunds; folded contributions stay in contested layer amounts
but never confer eligibility. Reject contested layers without eligible claimants.
Final balances live in a separate immutable ledger, not a pre-settlement snapshot.

Each pot uses its own tied eligible winners. Divide by integer quotient and give
one remainder chip to each of the first distinct winning seats clockwise strictly
after the button, wrapping; restart for each pot. This implements the existing PP
convention and preserves ADR 0004/0005 mismatch findings.

Showdown exposure is the union of nonfolded hands winning at least one contested
pot plus hands already legitimately exposed. This deterministic minimum justifies
every award without automatically exposing all losing hands. No voluntary mucking
choice, showdown action order or early exposure behavior is introduced. Fold
termination reveals no hands and needs neither a complete board nor an evaluator.
Abstract 2–9-player accounting validation does not prove legal multiway histories;
executable integration remains validated heads-up terminal states only.

## V0.3D lifecycle/replay clarifications (same rules identifier)

Normal full-hand execution derives successive postflop origins from the prior
validated hand, burns/deals the already specified3/1/1 board and automatically runs
out when no meaningful response remains. Fold deals no later cards. Settlement
retains all old refunds across street boundaries and never credits them twice.
Final absolute ledger remains separate from pre-settlement table balances.

Full-hand IDs/fork-path bindings, event revisions and replay/serialization budgets
are software provenance/resource conventions, not new poker rules. Public histories
exclude hole/burn/deck/seed and hidden rank evidence; only required showdown exposure
is added. See lifecycle-v1.md and replay-format-v1.md. Existing lower-level trusted
snapshot imports are not a complete full-hand history claim. No tournament, rake,
multiway betting, extra runout, strategy or house-rule behavior is introduced.
