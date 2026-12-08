"""Bounded installed-provider audit; research only, never a production adapter."""

from hashlib import sha256
from importlib.metadata import distribution
import inspect
import json
from pathlib import Path

from pokerkit import NoLimitTexasHoldem, State
from scripts.simulator_feasibility import fixtures


def main() -> None:
    metadata = distribution('pokerkit')
    path = Path(inspect.getfile(State))
    factory = inspect.signature(NoLimitTexasHoldem.create_state)
    results = fixtures()  # Existing research harness preserves ambient RNG.
    print(json.dumps({
        'version': metadata.version, 'license': metadata.metadata['License'],
        'requires_python': metadata.metadata['Requires-Python'], 'dependencies': metadata.requires,
        'factory_signature': str(factory),
        'injected_rng_parameter': 'rng' in factory.parameters,
        'state_source_sha256': sha256(path.read_bytes()).hexdigest(),
        'inspected_members': ['NoLimitTexasHoldem.__call__', 'State._setup',
                              'State.min_completion_betting_or_raising_to_amount', 'State.push_chips'],
        'public_factory_constructs_State_directly': 'return State(' in inspect.getsource(NoLimitTexasHoldem.__call__),
        'initialization_calls_global_shuffle': 'shuffle(self.deck_cards)' in inspect.getsource(State._setup),
        'independent_fixture_results': results,
        'decision': 'PP-owned heads-up betting transitions; PokerKit evaluation/comparison only',
        'limits': 'Finite pinned-source investigation, not proof about all versions/providers. '
                  'No production workaround, monkeypatch, RNG save/restore or simulator adoption.',
    }, indent=2))


if __name__ == '__main__':
    main()
