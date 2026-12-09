#!/usr/bin/env python3
import ast
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BASELINE_PATH = ROOT / "docs" / "audit" / "IMPORT_BOUNDARY_BASELINE.json"
MODULES_PATH = ROOT / "backend" / "modules"


def violation_kind(module_name):
    if module_name == "backend.models" or module_name.startswith("backend.models."):
        return "legacy_models"
    if module_name == "backend.plugins" or module_name.startswith("backend.plugins."):
        return "plugins"
    return None


def find_violations():
    violations = []
    for path in sorted(MODULES_PATH.rglob("*.py")):
        if "__pycache__" in path.parts:
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except (SyntaxError, UnicodeDecodeError):
            continue
        for node in ast.walk(tree):
            module_name = None
            if isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module:
                names = [node.module]
            else:
                continue
            for name in names:
                kind = violation_kind(name)
                if kind:
                    line = getattr(node, "lineno", 1)
                    violations.append(
                        {
                            "file": path.relative_to(ROOT).as_posix(),
                            "line": line,
                            "kind": kind,
                            "import": name,
                        }
                    )
    return violations


def main():
    violations = find_violations()
    baseline = json.loads(BASELINE_PATH.read_text(encoding="utf-8"))
    allowed = baseline["allowed_violations"]
    if len(violations) > allowed:
        print(
            f"Import boundary violations increased: {len(violations)} "
            f"(baseline: {allowed})"
        )
        for item in violations[:20]:
            print(
                f"- {item['file']}:{item['line']} "
                f"{item['kind']} -> {item['import']}"
            )
        raise SystemExit(1)
    print(
        f"Import boundary baseline respected: {len(violations)} "
        f"(baseline: {allowed})"
    )


if __name__ == "__main__":
    main()
