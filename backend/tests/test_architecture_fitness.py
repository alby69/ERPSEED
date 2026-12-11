"""Architecture fitness checks for the real repository, not only manifests."""

from __future__ import annotations

import ast
from pathlib import Path


MODULES_ROOT = Path(__file__).resolve().parents[1] / "modules"


def _module_names() -> set[str]:
    return {
        path.name
        for path in MODULES_ROOT.iterdir()
        if path.is_dir() and not path.name.startswith("__")
    }


def _module_import_graph() -> dict[str, set[str]]:
    modules = _module_names()
    graph: dict[str, set[str]] = {module: set() for module in modules}

    for module in modules:
        for path in (MODULES_ROOT / module).rglob("*.py"):
            if "__pycache__" in path.parts:
                continue
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    imported_names = [alias.name for alias in node.names]
                elif isinstance(node, ast.ImportFrom) and node.module:
                    imported_names = [node.module]
                else:
                    continue

                for imported_name in imported_names:
                    parts = imported_name.split(".")
                    if len(parts) < 3 or parts[:2] != ["backend", "modules"]:
                        continue
                    other_module = parts[2]
                    if other_module in modules and other_module != module:
                        graph[module].add(other_module)

    return graph


def _cyclic_components(graph: dict[str, set[str]]) -> list[list[str]]:
    """Return strongly connected components with a cycle."""
    indices: dict[str, int] = {}
    lowlinks: dict[str, int] = {}
    stack: list[str] = []
    on_stack: set[str] = set()
    components: list[list[str]] = []

    def connect(node: str) -> None:
        indices[node] = lowlinks[node] = len(indices)
        stack.append(node)
        on_stack.add(node)

        for dependency in graph[node]:
            if dependency not in indices:
                connect(dependency)
                lowlinks[node] = min(lowlinks[node], lowlinks[dependency])
            elif dependency in on_stack:
                lowlinks[node] = min(lowlinks[node], indices[dependency])

        if lowlinks[node] != indices[node]:
            return

        component: list[str] = []
        while True:
            member = stack.pop()
            on_stack.remove(member)
            component.append(member)
            if member == node:
                break

        if len(component) > 1 or node in graph[node]:
            components.append(sorted(component))

    for node in graph:
        if node not in indices:
            connect(node)

    return components


def test_actual_backend_modules_import_graph_is_acyclic():
    components = _cyclic_components(_module_import_graph())
    assert components == []


def _declared_dependency_name(dependency: str) -> str:
    return dependency.split("@", 1)[0]


def test_actual_cross_module_imports_are_declared_in_manifests():
    """SPEC-01: actual imports are declared in requires or optional."""
    from backend.app import ModuleRegistry

    registry = ModuleRegistry.scan(MODULES_ROOT)
    manifests = {manifest.name: manifest for manifest in registry.list()}
    undeclared: list[str] = []

    for module, dependencies in _module_import_graph().items():
        manifest = manifests[module]
        allowed = {
            _declared_dependency_name(dependency)
            for dependency in [*manifest.requires, *manifest.optional]
        }
        for dependency in sorted(dependencies - allowed):
            undeclared.append(f"{module}->{dependency}")

    assert undeclared == []
