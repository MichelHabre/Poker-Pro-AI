"""Non-strategic demo schedules. Selected observations are the only poker input."""
from random import Random
from poker_pro_ai.core.game_actions import Action, ActionKind
from poker_pro_ai.core.hand_types import HandObservation

DEMO_NAMES = ('check-call', 'seeded-random', 'prescribed-bet', 'all-in')


def scripted_action(view: HandObservation, schedule: str, rng: Random) -> Action:
    """Choose advertised values for UI testing; no equity, hidden state or strategy."""
    if schedule not in DEMO_NAMES or not view.legal:
        raise ValueError('Unavailable demonstration')
    legal = view.legal
    if schedule == 'seeded-random':
        descriptor = rng.choice(legal)
        amount = (None if descriptor.minimum is None else
                  rng.randint(descriptor.minimum, descriptor.maximum or descriptor.minimum))
    else:
        aggressive = tuple(d for d in legal if d.kind in (ActionKind.BET, ActionKind.RAISE))
        already_bet = any(e.round.value == view.player.public.table.phase.value and e.action.kind in (ActionKind.BET, ActionKind.RAISE)
                          for e in view.player.public.table.history)
        descriptor = (aggressive[-1] if aggressive and (schedule == 'all-in' or (schedule == 'prescribed-bet' and not already_bet))
                      else next(d for d in legal if d.kind in (ActionKind.CHECK, ActionKind.CALL)))
        amount = descriptor.maximum if schedule == 'all-in' else descriptor.minimum
    return Action(descriptor.kind, amount)
