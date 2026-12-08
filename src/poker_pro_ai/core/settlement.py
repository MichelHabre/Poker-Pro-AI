"""Pure contribution-layer accounting and actual (never estimated) settlement."""

from dataclasses import dataclass, field

from poker_pro_ai.core.cards import Card, validate_cards
from poker_pro_ai.core.evaluation import EvaluatedHand, HandEvaluator
from poker_pro_ai.core.game_config import PlayerId, SeatId
from poker_pro_ai.core.game_state import PrivatePlayerState, TerminalReason
from poker_pro_ai.core.settlement_types import (
    Allocation, ContestedPot, ContributionLayer, Eligibility, Participant,
    PlayerSettlement, PotPayout, PotPlan, RankEvidence, SettlementError,
    SettlementFailure, SettlementObservation, WinnerRecord, chip_label, hand_value, identities, records,
)


def construct_pots(participants: tuple[Participant, ...]) -> PotPlan:
    """O(n*k), n<=9: distinct caps partition net escrow, not historical wagers."""
    records(participants, Participant)
    layers = []
    lower = 0
    for upper in sorted({p.committed for p in participants if p.committed}):
        contributors = tuple(p.player for p in participants if p.committed >= upper)
        eligible = tuple(p.player for p in participants if p.committed >= upper and not p.folded)
        layers.append(ContributionLayer(lower, upper, contributors, Eligibility(eligible)))
        lower = upper
    return PotPlan(participants, tuple(layers))


def distribute(plan: PotPlan, button: SeatId, ranks: tuple[RankEvidence, ...],
               reason: TerminalReason) -> tuple[PotPayout, ...]:
    """Allocate each pot independently; order winners clockwise after the button."""
    records(ranks, RankEvidence)
    identities(tuple(r.player for r in ranks), empty=True)
    if not isinstance(button, SeatId) or button.value >= len(plan.participants):
        raise ValueError('Button must identify an occupied seat')
    live = tuple(p.player for p in plan.participants if not p.folded)
    if not isinstance(reason, TerminalReason) or len(live) < (2 if reason is TerminalReason.SHOWDOWN else 1):
        raise ValueError('Invalid terminal reason/live participants')
    if reason is TerminalReason.LAST_PLAYER and (len(live) != 1 or ranks):
        raise ValueError('Fold termination needs sole survivor and no evaluated ranks')
    needed = {p for pot in plan.pots for p in pot.layer.eligibility.players}
    values = {r.player: r.value for r in ranks}
    if reason is TerminalReason.SHOWDOWN and set(values) != needed:
        raise ValueError('Ranks must cover exactly eligible contested hands')
    payouts = []
    ordered = plan.participants[button.value+1:]+plan.participants[:button.value+1]
    for index, pot in enumerate(plan.pots):
        eligible = pot.layer.eligibility.players
        if reason is TerminalReason.LAST_PLAYER:
            winners = live
            if live[0] not in eligible:
                raise SettlementFailure(SettlementError.INVALID_ELIGIBILITY)
        else:
            strongest = max(values[p] for p in eligible)
            winners = tuple(p.player for p in ordered if p.player in eligible and values[p.player] == strongest)
        quotient, remainder = divmod(pot.amount, len(winners))
        payouts.append(PotPayout(WinnerRecord(index, winners),
            tuple(Allocation(p, quotient+(i < remainder)) for i, p in enumerate(winners))))
    return tuple(payouts)


@dataclass(frozen=True, slots=True)
class SettlementResult:
    """Final absolute ledger, NOT a schema-1 snapshot or additive bankroll command.

    Privileged comparison evidence is redacted. Public access uses observation().
    Recalculation is deterministic and has no mutable payout application lifecycle.
    """

    plan: PotPlan
    button: SeatId
    reason: TerminalReason
    ranks: tuple[RankEvidence, ...] = field(repr=False)
    payouts: tuple[PotPayout, ...]
    board: tuple[Card, ...]
    exposed: tuple[PrivatePlayerState, ...]
    refund_provenance_complete: bool = False
    schema_version: int = 1
    chip_unit: str = "research-chip"

    def __post_init__(self) -> None:
        self.validate()

    def validate(self) -> None:
        chip_label(self.chip_unit)
        if not isinstance(self.plan, PotPlan):
            raise ValueError('Expected PotPlan')
        if type(self.schema_version) is not int or self.schema_version != 1:
            raise ValueError('Unsupported settlement schema')
        if type(self.refund_provenance_complete) is not bool:
            raise ValueError('Expected refund provenance completeness flag')
        records(self.payouts, PotPayout)
        if self.payouts != distribute(self.plan, self.button, self.ranks, self.reason):
            raise ValueError('Payouts disagree with eligible ranks/clockwise split')
        if type(self.board) is not tuple:
            raise ValueError('Expected immutable board')
        records(self.exposed, PrivatePlayerState)
        identities(tuple(h.player for h in self.exposed), empty=True)
        validate_cards(self.board+tuple(c for h in self.exposed for c in h.hole_cards))
        live = {p.player for p in self.plan.participants if not p.folded}
        exposed = {h.player for h in self.exposed}
        winners = {p for pay in self.payouts for p in pay.winners.players}
        if not exposed <= live:
            raise ValueError('Only nonfolded known participants may be exposed')
        if self.reason is TerminalReason.SHOWDOWN:
            if len(self.board) != 5 or not winners <= exposed:
                raise ValueError('Showdown requires board and exposed winning hands')
        elif len(self.board) not in (0, 3, 4, 5) or self.exposed:
            raise ValueError('Fold termination reveals no hands')
        for pot, pay in zip(self.plan.pots, self.payouts):
            if sum(a.amount for a in pay.allocations) != pot.amount:
                raise ValueError('Per-pot conservation failed')
        if sum(e.final_stack for e in self.entries) != sum(p.starting for p in self.plan.participants):
            raise ValueError('Final supply not conserved')
        if sum(e.profit for e in self.entries) != 0:
            raise ValueError('Net hand profit not zero-sum')

    @property
    def entries(self) -> tuple[PlayerSettlement, ...]:
        return tuple(PlayerSettlement(p,
            sum(r.amount for r in self.plan.refunds if r.player == p.player),
            sum(a.amount for pay in self.payouts for a in pay.allocations if a.player == p.player))
            for p in self.plan.participants)

    def observation(self) -> SettlementObservation:
        """No rank evidence, evaluator, private state, deck, burns or seed."""
        self.validate()
        return SettlementObservation(self.reason, self.entries, self.plan.pots,
                                     self.payouts, self.board, self.exposed, chip_unit=self.chip_unit)


def settle(participants: tuple[Participant, ...], button: SeatId, reason: TerminalReason,
           board: tuple[Card, ...] = (), private: tuple[PrivatePlayerState, ...] = (),
           evaluator: HandEvaluator | None = None, already_exposed: tuple[PlayerId, ...] = (),
           refund_provenance_complete: bool = False, chip_unit: str = "research-chip") -> SettlementResult:
    """Privileged abstract accounting boundary; no claim of full hand reachability.

    Fold ignores no invalid cards: supplied board must be valid, but private hands
    and evaluator are unnecessary. Showdown evaluates each pot-eligible hand once.
    Returns fixed failure codes, never evaluator exceptions containing private data.
    """
    try:
        plan = construct_pots(participants)
        if type(board) is not tuple:
            raise ValueError('Expected board tuple')
        validate_cards(board)
        identities(already_exposed, empty=True)
        records(private, PrivatePlayerState)
        identities(tuple(h.player for h in private), empty=True)
        known = {p.player for p in participants}
        if any(h.player not in known for h in private):
            raise ValueError('Unknown private identity')
        validate_cards(board+tuple(c for h in private for c in h.hole_cards))
        ranks = []
        exposed: tuple[PrivatePlayerState, ...] = ()
        if reason is TerminalReason.SHOWDOWN:
            if len(board) != 5:
                raise ValueError('Showdown requires complete board')
            needed = {p for pot in plan.pots for p in pot.layer.eligibility.players}
            hands = {h.player: h for h in private}
            live = {p.player for p in participants if not p.folded}
            if not set(already_exposed) <= live or not (needed | set(already_exposed)) <= set(hands):
                raise ValueError('Missing eligible/exposed hands')
            for p in participants:
                if p.player not in needed:
                    continue
                cards = hands[p.player].hole_cards+board
                try:
                    if evaluator is None:
                        raise ValueError('Evaluator required')
                    evaluated = evaluator.evaluate(cards)
                    if not isinstance(evaluated, EvaluatedHand):
                        raise ValueError('Expected EvaluatedHand')
                    hand_value(evaluated.value)
                    if type(evaluated.best_five) is not tuple or len(validate_cards(evaluated.best_five)) != 5:
                        raise ValueError('Expected five distinct cards')
                    if not set(evaluated.best_five) <= set(cards):
                        raise ValueError('Representative contains unrelated cards')
                except Exception:
                    raise SettlementFailure(SettlementError.EVALUATOR) from None
                ranks.append(RankEvidence(p.player, evaluated.value))
            rank_tuple = tuple(ranks)
            payouts = distribute(plan, button, rank_tuple, reason)
            exposed_ids = set(already_exposed) | {p for pay in payouts for p in pay.winners.players}
            exposed = tuple(hands[p.player] for p in participants if p.player in exposed_ids)
        else:
            if already_exposed:
                raise ValueError('Fold termination cannot reveal hands')
            rank_tuple = ()
            payouts = distribute(plan, button, (), reason)
        return SettlementResult(plan, button, reason, rank_tuple, payouts, board, exposed,
                                refund_provenance_complete, chip_unit=chip_unit)
    except SettlementFailure:
        raise
    except (ValueError, TypeError, AttributeError):
        raise SettlementFailure(SettlementError.INVALID_INPUT) from None
