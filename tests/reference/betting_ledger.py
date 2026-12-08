"""Independent integer cashflow ledger and hand-derived rights fixtures.

No imports from production betting modules or PokerKit. Not a second game engine:
closure is supplied by explicit fixtures or checked separately by bounded searches.
"""

from dataclasses import dataclass

# last wager (None=unacted/check), current high, last full increment, expected right
REOPEN_CASES = (
    (10, 14, 8, False), (10, 17, 8, False), (10, 18, 8, True),
    (14, 18, 8, False), (14, 22, 8, True), (None, 1, 2, True),
    (1, 2, 2, False), (1, 3, 2, True), (2, 10, 8, True),
    (None, 0, 2, True), (18, 18, 8, False),
)


@dataclass
class Ledger:
    """Money moves only by explicit spending and refunds, never by hand values."""

    stacks: list[int]
    street: list[int]
    total: list[int]

    def spend(self, player: int, kind: str, amount: int | None) -> int:
        additional = 0
        if kind in ('call', 'bet'):
            assert amount is not None
            additional = amount
        elif kind == 'raise':
            assert amount is not None
            additional = amount - self.street[player]
        assert 0 <= additional <= self.stacks[player]
        self.stacks[player] -= additional
        self.street[player] += additional
        self.total[player] += additional
        return additional

    def normalize(self) -> tuple[int, int] | None:
        # Independent two-player unmatched-layer arithmetic.
        if self.street[0] == self.street[1]:
            return None
        player = self.street.index(max(self.street))
        amount = max(self.street)-min(self.street)
        self.stacks[player] += amount
        self.street[player] -= amount
        self.total[player] -= amount
        return player, amount
