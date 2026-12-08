"""Bounded PokerKit 0.7.8 research fixtures; NOT a production simulator adapter.

Run from repository root: python scripts/simulator_feasibility.py.
The scoped shuffle patch is deliberately single-threaded research only. It avoids
upstream global RNG mutation during construction, not a deployable RNG solution.
All holes, burns and boards are explicit. No unknown-card/random automations.
"""

from copy import deepcopy
from unittest.mock import patch
import warnings
import random

from pokerkit import Automation, Mode, NoLimitTexasHoldem, State

AUTOMATIONS = (
    Automation.ANTE_POSTING, Automation.BET_COLLECTION,
    Automation.BLIND_OR_STRADDLE_POSTING, Automation.RUNOUT_COUNT_SELECTION,
    Automation.HOLE_CARDS_SHOWING_OR_MUCKING, Automation.HAND_KILLING,
    Automation.CHIPS_PUSHING, Automation.CHIPS_PULLING,
)


def create(stacks: tuple[int, ...] = (200, 200), blinds: tuple[int, int] = (1, 2)) -> State:
    """Upstream HU indices are BB=0, button/SB=1; multiway SB=0, BB=1."""
    with patch('pokerkit.state.shuffle', lambda cards: None):
        return NoLimitTexasHoldem.create_state(
            AUTOMATIONS, True, 0, blinds, blinds[1], stacks, len(stacks), mode=Mode.CASH_GAME,
        )


def dealt(stacks: tuple[int, ...] = (200, 200), holes: tuple[str, ...] = ('2c3d', '4c5d')) -> State:
    state = create(stacks)
    for cards in holes:
        state.deal_hole(cards)
    return state


def runout(state: State, board: tuple[str, str, str] = ('AsKsQs', 'Js', 'Ts'),
           burns: tuple[str, str, str] = ('6c', '6d', '6h')) -> None:
    for burn, cards in zip(burns, board):
        state.burn_card(burn)
        state.deal_board(cards)
        while state.actor_index is not None:
            state.check_or_call()


def _checkdown() -> State:
    """HU SB completes, BB checks, then both check every street; board ties."""
    state = dealt()
    state.check_or_call()
    state.check_or_call()
    runout(state)
    return state


def checkdown() -> State:
    """Research-only ambient RNG preservation; NOT thread-safe RNG injection."""
    before = random.getstate()
    try:
        return _checkdown()
    finally:
        random.setstate(before)


def fixtures() -> dict[str, object]:
    """Preserve ambient RNG while recording reserved-card helper consumption."""
    before = random.getstate()
    try:
        results = _fixtures()
        consumed = random.getstate() != before
        assert consumed  # Explicit dealing still reaches randomized reserve helpers.
        results['upstream_reserved_shuffle_consumes_rng'] = consumed
        return results
    finally:
        random.setstate(before)


def _fixtures() -> dict[str, object]:
    """Expected values below are hand-derived, not computed by a second PK path."""
    results: dict[str, object] = {}
    state = dealt()
    assert state.bets == [2, 1] and state.actor_index == 1
    assert state.min_completion_betting_or_raising_to_amount == 4
    try:
        state.complete_bet_or_raise_to(3)
    except ValueError:
        pass
    else:
        raise AssertionError('Non-all-in underraise accepted')
    state.complete_bet_or_raise_to(6)
    assert state.bets == [2, 6] and state.actor_index == 0
    assert state.min_completion_betting_or_raising_to_amount == 10
    results['heads_up_raise_to'] = list(state.bets)
    state = dealt()
    state.fold()
    assert not state.status and state.stacks == [201, 199]
    results['fold_uncalled_return_stacks'] = list(state.stacks)
    state = dealt()
    state.check_or_call(); state.check_or_call()
    state.burn_card('6c'); state.deal_board('AsKsQs')
    assert state.actor_index == 0
    results['heads_up_postflop_actor'] = state.actor_index
    state = checkdown()
    assert not state.status and state.stacks == [200, 200]
    results['heads_up_split_stacks'] = list(state.stacks)
    state = dealt((50, 100, 200), ('AcAd', 'KcKd', 'TcTd'))
    assert state.actor_index == 2 and state.bets == [1, 2, 0]
    state.complete_bet_or_raise_to(200)
    state.check_or_call(); state.check_or_call()
    pots = [(p.amount, tuple(p.player_indices)) for p in state.pots]
    assert pots == [(150, (0, 1, 2)), (100, (1, 2))]
    runout(state, ('2h7d9c', 'Js', 'Qc'), ('3c', '3d', '3h'))
    assert not state.status and state.stacks == [150, 100, 100]
    results['side_pot_layers'] = pots
    results['side_pot_stacks'] = list(state.stacks)
    # Short all-in 10 -> 14 is less than the previous full raise 8.
    state = dealt((200, 14, 200), ('AcAd', 'KcKd', 'TcTd'))
    state.complete_bet_or_raise_to(10)  # button index 2 opens to 10
    state.check_or_call()             # SB calls 9
    state.complete_bet_or_raise_to(14) # BB short all-in
    assert state.actor_index == 2 and not state.can_complete_bet_or_raise_to()
    assert state.checking_or_calling_amount == 4
    results['short_raise_reopens'] = state.can_complete_bet_or_raise_to()
    # Full all-in 10 -> 18 reopens to 26.
    state = dealt((200, 18, 200), ('AcAd', 'KcKd', 'TcTd'))
    state.complete_bet_or_raise_to(10); state.check_or_call()
    state.complete_bet_or_raise_to(18)
    assert state.actor_index == 2 and state.min_completion_betting_or_raising_to_amount == 26
    results['full_raise_minimum'] = state.min_completion_betting_or_raising_to_amount
    # Two short raises 10->14->18 collectively reopen the first raiser.
    state = dealt((14, 18, 200, 200), ('AcAd', 'KcKd', 'TcTd', '8c8d'))
    state.complete_bet_or_raise_to(10)  # index2
    state.check_or_call()             # index3
    state.complete_bet_or_raise_to(14); state.complete_bet_or_raise_to(18)
    assert state.actor_index == 2 and state.min_completion_betting_or_raising_to_amount == 26
    results['cumulative_short_raise_minimum'] = state.min_completion_betting_or_raising_to_amount
    # A checker can raise a short opening all-in: 0 -> 1, full increment 2.
    state = dealt((200, 3, 200), ('AcAd', 'KcKd', 'TcTd'))
    for _ in range(3):
        state.check_or_call()
    state.burn_card('3c'); state.deal_board('2h7d9c')
    state.check_or_call(); state.complete_bet_or_raise_to(1)
    assert state.actor_index == 2 and state.min_completion_betting_or_raising_to_amount == 3
    state.check_or_call()
    assert state.actor_index == 0 and state.min_completion_betting_or_raising_to_amount == 3
    results['checked_then_short_open_minimum'] = 3
    # 3 chips; SB folds, BB and button tie. BB (left of button) gets odd chip.
    with patch('pokerkit.state.shuffle', lambda cards: None):
        state = NoLimitTexasHoldem.create_state(AUTOMATIONS, True, 0, (1, 1), 1,
                                                (10, 10, 10), 3, mode=Mode.CASH_GAME)
    for hand in ('2c3d', '4c5d', '7c8d'):
        state.deal_hole(hand)
    state.check_or_call()
    # Upstream warns on voluntary free folds; isolate the expected warning.
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always', UserWarning)
        state.fold()
    assert len(caught) == 1 and 'no reason' in str(caught[0].message)
    state.check_or_call()
    runout(state)
    assert not state.status and state.stacks == [9, 11, 10]
    results['odd_chip_stacks'] = list(state.stacks)
    # Five contributors, three tied winners: two remainder chips expose a second
    # convention gap. PP spreads them across winners; PK gives both to the first.
    with patch('pokerkit.state.shuffle', lambda cards: None):
        state = NoLimitTexasHoldem.create_state(AUTOMATIONS, True, 0, (1, 1), 1,
                                                (10, 10, 10, 10, 10), 5, mode=Mode.CASH_GAME)
    for hand in ('2c3d', '4c5d', '7c8d', '9cTd', 'JcQd'):
        state.deal_hole(hand)
    for _ in range(3):
        state.check_or_call()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always', UserWarning)
        state.fold(); state.fold()
    assert len(caught) == 2 and all('no reason' in str(w.message) for w in caught)
    runout(state)
    assert not state.status and state.stacks == [9, 9, 12, 10, 10]
    results['multiple_odd_chips_gap'] = {'pp_stacks': [9, 9, 11, 11, 10],
                                         'observed_stacks': list(state.stacks)}
    # Document a real rules mismatch, not an expected-success adoption fixture:
    # under PP v1 a short BB still leaves nominal bring-in 2, minimum raise-to 4.
    state = dealt((200, 1, 200), ('AcAd', 'KcKd', 'TcTd'))
    assert state.checking_or_calling_amount == 1
    assert state.min_completion_betting_or_raising_to_amount == 3
    results['short_big_blind_gap'] = {'pp_call': 2, 'observed_call': 1,
                                    'pp_min_raise_to': 4, 'observed_min_raise_to': 3}
    # deep-copy is independent, not an upstream persistent-tree API.
    original = dealt()
    branch = deepcopy(original)
    branch.fold()
    assert original.status and original.actor_index == 1 and original.stacks == [198, 199]
    assert not branch.status
    assert checkdown().operations == checkdown().operations
    results['copy_and_explicit_replay'] = True
    return results


def main() -> None:
    import json
    print(json.dumps(fixtures(), indent=2))


if __name__ == '__main__':
    main()
