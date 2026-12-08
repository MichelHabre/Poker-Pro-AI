"""Independent bounded chip-by-chip oracle; imports no PP or PokerKit helpers."""


def reference(contributions: tuple[int, ...], folded: tuple[bool, ...],
              ranks: tuple[int, ...], button: int) -> tuple[list[tuple[int, tuple[int, ...]]], list[int], list[int]]:
    """Group unit-height chip slices by contributor set, then award each chip."""
    groups: dict[tuple[int, ...], int] = {}
    refunds = [0]*len(contributions)
    awards = [0]*len(contributions)
    for height in range(1, max(contributions, default=0)+1):
        paid = tuple(i for i, amount in enumerate(contributions) if amount >= height)
        if len(paid) == 1:
            refunds[paid[0]] += 1
        else:
            groups[paid] = groups.get(paid, 0)+len(paid)
    pots = []
    for paid, amount in groups.items():
        eligible = [i for i in paid if not folded[i]]
        if not eligible:
            raise ValueError('No eligible winner')
        best = max(ranks[i] for i in eligible)
        tied = [i for offset in range(1,len(contributions)+1)
                if (i := (button+offset)%len(contributions)) in eligible and ranks[i] == best]
        for chip in range(amount):
            awards[tied[chip%len(tied)]] += 1
        pots.append((amount,tuple(eligible)))
    return pots, refunds, awards
