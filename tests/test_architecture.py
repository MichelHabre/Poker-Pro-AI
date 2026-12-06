"""Guard architectural boundaries before domain implementations are introduced."""

import ast
from importlib import import_module
from importlib.metadata import distribution
from pathlib import Path
import sys

import pytest


LAYERS = {
    "core": set(),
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
    assert package.version == "0.1.0"
    assert package.metadata["Requires-Python"] == ">=3.11"
    assert (PACKAGE / "py.typed").is_file()
    runtime = [req for req in package.requires or [] if "extra ==" not in req]
    assert runtime == []


@pytest.mark.parametrize("layer", LAYERS)
def test_layer_imports(layer: str) -> None:
    """All declared boundaries are importable from the package installation."""
    assert import_module(f"poker_pro_ai.{layer}").__doc__
