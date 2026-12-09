"""Independent physical-deck and cashflow checks; no orchestration/betting imports."""


def cards_at(deck: tuple[int, ...], button: int, board_length: int) -> tuple[tuple[tuple[int, ...], ...], tuple[int, ...], tuple[int, ...], tuple[int, ...]]:
    holes: list[list[int]] = [[],[]]
    cursor = 0
    for _ in range(2):
        for seat in ((button+1)%2,button):
            holes[seat].append(deck[cursor]); cursor += 1
    board: list[int] = []
    burns: list[int] = []
    for size in (3,1,1):
        if len(board) == board_length:
            break
        burns.append(deck[cursor]);cursor += 1
        board.extend(deck[cursor:cursor+size]);cursor += size
    assert len(board)==board_length
    return tuple(tuple(h) for h in holes),tuple(board),tuple(burns),deck[cursor:]


def cashflow(stacks: tuple[int, ...], button: int, blinds: tuple[int, int],
             events: tuple[tuple[str, int, str, int, int], ...]) -> tuple[list[int], list[int], list[int]]:
    """Events are primitive (type,seat,action,amount,actual). Re-derive spending."""
    remaining = list(stacks)
    net = [0,0]
    street = [0,0]
    returned = [0,0]
    for seat, blind in ((button,blinds[0]),(1-button,blinds[1])):
        paid = min(remaining[seat],blind)
        remaining[seat] -= paid;net[seat] += paid;street[seat] += paid
    for kind, seat, action, amount, actual in events:
        if kind=='action':
            spent = amount-street[seat] if action=='raise' else (amount if action in ('call','bet') else 0)
            assert spent==actual and 0<=spent<=remaining[seat]
            remaining[seat]-=spent;net[seat]+=spent;street[seat]+=spent
        elif kind=='return':
            assert amount==max(0,street[seat]-street[1-seat])
            remaining[seat]+=amount;net[seat]-=amount;street[seat]-=amount;returned[seat]+=amount
        elif kind=='board':
            assert street[0]==street[1]
            street=[0,0]
        assert sum(remaining)+sum(net)==sum(stacks)
        assert all(remaining[i]+net[i]==stacks[i] for i in (0,1))
    return remaining,net,returned
