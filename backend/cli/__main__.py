"""CLI entry point for the ``backend.cli`` package.

Supports ``python -m backend.cli <command>`` and is used by the root
``erpseed`` launcher. Commands:

- ``modules list|enable|disable|graph [--format text|mermaid]``
- ``bootstrap [--email ... --password ...]``
- ``scaffold_module``
- ``schema <args...>``
"""
import argparse
import getpass
import os
import sys
from pathlib import Path

from backend.cli.scaffold import main as scaffold_main
from backend.create_admin import bootstrap_admin
from backend.app import ModuleRegistry


def _modules_main(argv: list[str]) -> int:
    default_state_path = (
        Path(__file__).resolve().parents[1] / "instance" / "modules.yaml"
    )
    state_path = Path(os.getenv("ERPSEED_MODULES_STATE", str(default_state_path)))
    registry = ModuleRegistry.scan(
        Path(__file__).resolve().parents[1] / "modules",
        state_path=state_path,
    )
    action = argv[0] if argv else "list"
    if action == "list":
        for manifest in registry.list():
            state = "enabled" if registry.is_enabled(manifest.name) else "disabled"
            print(f"{manifest.name}@{manifest.version} [{state}]")
        return 0
    if action == "graph":
        fmt = "text"
        graph_args = argv[1:]
        if graph_args:
            if len(graph_args) == 2 and graph_args[0] == "--format":
                fmt = graph_args[1]
            elif len(graph_args) == 1 and graph_args[0].startswith("--format="):
                fmt = graph_args[0].split("=", 1)[1]
            else:
                print(
                    "Uso: python -m backend.cli modules graph "
                    "[--format text|mermaid]",
                    file=sys.stderr,
                )
                return 2
        try:
            print(registry.graph(fmt=fmt))
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            return 2
        return 0
    if action in ("enable", "disable"):
        if len(argv) != 2:
            print(
                f"Uso: python -m backend.cli modules {action} <name>",
                file=sys.stderr,
            )
            return 2
        try:
            getattr(registry, action)(argv[1])
            print(f"Module '{argv[1]}' {action}d")
        except (KeyError, ValueError) as exc:
            print(str(exc), file=sys.stderr)
            return 2
        return 0
    print(
        "Uso: python -m backend.cli modules list|enable|disable|graph "
        "[--format text|mermaid]",
        file=sys.stderr,
    )
    return 2


def _bootstrap_main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Crea il primo amministratore ERPSeed.")
    parser.add_argument("--email")
    parser.add_argument("--password")
    args = parser.parse_args(argv)
    password = args.password
    if password is None:
        password = getpass.getpass("Password del primo amministratore: ")
        confirmation = getpass.getpass("Conferma password: ")
        if password != confirmation:
            parser.error("Le password non coincidono.")
    bootstrap_admin(args.email, password)
    return 0


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args:
        scaffold_main()
        return 0
    command, rest = args[0], args[1:]
    if command == "schema":
        from backend.schema.cli import main as schema_main

        return schema_main(rest)
    if command == "modules":
        return _modules_main(rest)
    if command == "bootstrap":
        return _bootstrap_main(rest)
    if command == "scaffold_module":
        sys.argv = [sys.argv[0], *rest]
        scaffold_main()
        return 0
    sys.argv = [sys.argv[0], *rest]
    scaffold_main()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
