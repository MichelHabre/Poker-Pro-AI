"""Guard architectural boundaries before domain implementations are introduced."""

import ast
from importlib import import_module
from importlib.metadata import distribution
from pathlib import Path
import sys

import pytest


LAYERS = {
    "core": set(),
    "research": {"core"},
    "adapters": {"core"},
    "training": {"core", "adapters"},
    "api": {"core", "adapters"},
    "interfaces": {"api"},
}
PACKAGE = Path(import_module("poker_pro_ai").__file__).parent


def imported_names(path: Path) -> list[str]:
    """Resolve static imports, including relative imports within the package."""
    parts = list(path.relative_to(PACKAGE.parent).with_suffix("").parts)
    parent = parts[:-1]
    names = []
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            names.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            prefix = parent[: len(parent) - node.level + 1] if node.level else []
            base = prefix + (node.module.split(".") if node.module else [])
            names.append(".".join(base))
            names.extend(".".join(base + [alias.name]) for alias in node.names)
    return names


@pytest.mark.parametrize("layer", LAYERS)
def test_dependency_direction(layer: str) -> None:
    """Core stays stdlib-only; outer layers follow documented directions."""
    for path in (PACKAGE / layer).rglob("*.py"):
        for name in imported_names(path):
            parts = name.split(".")
            if parts[0] == "poker_pro_ai" and len(parts) > 1:
                assert parts[1] in LAYERS[layer] | {layer}, (path, name)
            elif layer == "core" and parts[0] != "poker_pro_ai":
                assert parts[0] in sys.stdlib_module_names, (path, name)


def test_installed_distribution() -> None:
    """Check installed metadata and PEP 561 marker, without sys.path overrides."""
    package = distribution("poker-pro-ai")
    assert package.version == "0.4.0a1"
    assert package.metadata["Requires-Python"] == ">=3.11"
    assert (PACKAGE / "py.typed").is_file()
    runtime = [req for req in package.requires or [] if "extra ==" not in req]
    assert runtime == []


@pytest.mark.parametrize("layer", LAYERS)
def test_layer_imports(layer: str) -> None:
    """All declared boundaries are importable from the package installation."""
    assert import_module(f"poker_pro_ai.{layer}").__doc__


def test_core_imports_without_optional_dependencies() -> None:
    """Exercise the core without site-packages, including PokerKit, on sys.path."""
    import subprocess

    code = f'''
import sys
from importlib.util import find_spec
sys.path.insert(0, {str(PACKAGE.parent)!r})
assert find_spec("pokerkit") is None
from poker_pro_ai.core.extensive_game import traverse
from poker_pro_ai.research.kuhn import KuhnGame
assert len(traverse(KuhnGame())) == 55
from poker_pro_ai.core.cards import Card, starting_classes
from poker_pro_ai.core.deck import Deck
from poker_pro_ai.core.evaluation import HandEvaluator
assert Card.parse("As").code == 51
assert len(starting_classes()) == 169
assert len(Deck(seed=17)) == 52
from poker_pro_ai.core.probability import hypergeometric
from poker_pro_ai.core.ranges import WeightedRange
from poker_pro_ai.core.equity import EquityScenario, EquityEngine
from poker_pro_ai.core.evaluation import EvaluatedHand, HandValue, HandCategory
assert hypergeometric(47,9,1,1).numerator == 9
class ConstantEvaluator:
    def evaluate(self, cards):
        return EvaluatedHand(HandValue(HandCategory.HIGH_CARD,(14,)),tuple(cards)[:5])
scenario=EquityScenario((Card(50),Card(51)),
    (WeightedRange.known((Card(5),Card(6))),),tuple(Card(i) for i in range(5)))
source = EquityEngine(ConstantEvaluator()).exact(scenario)
assert source.equity.denominator == 2
from poker_pro_ai.core.expected_value import ChipDistribution
from poker_pro_ai.core.decision_math import TerminalCall
from poker_pro_ai.core.equity_value import value_equity
assert ChipDistribution([(-1,0.5),(1,0.5)]).mean == 0
assert value_equity(source, TerminalCall(150,50).equity_model).net_value == 50
from poker_pro_ai.core.hand_engine import HandEngine, binding
from poker_pro_ai.core.trusted_hand import TrustedHandEngine
from poker_pro_ai.core.information_set import decision_information
from poker_pro_ai.core.hand_replay import dump_private_replay, load_private_replay
from poker_pro_ai.core.hand_types import HandId, EvaluatorIdentity, ReplayMetadata, HandRequest
from poker_pro_ai.core.settlement import construct_pots
from poker_pro_ai.core.settlement_types import Participant
from poker_pro_ai.core.game_config import PlayerId, SeatId
ps = (Participant(PlayerId('a'),SeatId(0),10,9,1),Participant(PlayerId('b'),SeatId(1),10,9,1))
assert construct_pots(ps).pots[0].amount == 2
from poker_pro_ai.core.settlement_integration import settle_betting
from poker_pro_ai.core.game_config import GameConfig
from poker_pro_ai.core.game_actions import Action, ActionKind
from poker_pro_ai.core.game_state import TableState, SimulatorState, observe
assert GameConfig.heads_up().big_blind == 2
assert Action(ActionKind.RAISE, 6).amount == 6
from poker_pro_ai.core.betting import initialize, legal_actions, apply_action, observe_betting
from poker_pro_ai.core.game_actions import ActionRequest
state = initialize(GameConfig.heads_up(), Deck(seed=17).remaining)
assert len(legal_actions(state)) == 3
actor = state.snapshot.table.actor
assert actor is not None
result = apply_action(state, ActionRequest(actor, Action(ActionKind.FOLD), 0))
assert result.state is not None and result.state.info.complete
assert observe_betting(result.state, actor).schema_version == 2
'''
    subprocess.run([sys.executable, '-I', '-S', '-c', code], check=True,
                   capture_output=True, text=True)
