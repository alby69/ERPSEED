"""
CLI entry point for backend.cli package.
Allows execution via `python -m backend.cli scaffold_module ...`
"""
import argparse
import getpass
import os
import sys
from backend.cli.scaffold import main as scaffold_main
from backend.create_admin import bootstrap_admin
from backend.app import ModuleRegistry
from pathlib import Path

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "schema":
        from backend.schema.cli import main as schema_main

        schema_main(sys.argv[2:])
    elif len(sys.argv) > 1 and sys.argv[1] == "modules":
        default_state_path = (
            Path(__file__).resolve().parents[1] / "instance" / "modules.yaml"
        )
        state_path = Path(
            os.getenv("ERPSEED_MODULES_STATE", str(default_state_path))
        )
        registry = ModuleRegistry.scan(
            Path(__file__).resolve().parents[1] / "modules",
            state_path=state_path,
        )
        action = sys.argv[2] if len(sys.argv) > 2 else "list"
        if action == "list":
            for manifest in registry.list():
                state = "enabled" if registry.is_enabled(manifest.name) else "disabled"
                print(f"{manifest.name}@{manifest.version} [{state}]")
        elif action == "graph":
            print(registry.graph())
        elif action in ("enable", "disable"):
            if len(sys.argv) != 4:
                raise SystemExit(f"Uso: python -m backend.cli modules {action} <name>")
            try:
                getattr(registry, action)(sys.argv[3])
                print(f"Module '{sys.argv[3]}' {action}d")
            except (KeyError, ValueError) as exc:
                raise SystemExit(str(exc))
        else:
            raise SystemExit("Uso: python -m backend.cli modules list|enable|disable|graph")
    elif len(sys.argv) > 1 and sys.argv[1] == "bootstrap":
        parser = argparse.ArgumentParser(
            description="Crea il primo amministratore ERPSeed."
        )
        parser.add_argument("--email")
        parser.add_argument("--password")
        args = parser.parse_args(sys.argv[2:])
        password = args.password
        if password is None:
            password = getpass.getpass("Password del primo amministratore: ")
            confirmation = getpass.getpass("Conferma password: ")
            if password != confirmation:
                parser.error("Le password non coincidono.")
        bootstrap_admin(args.email, password)
    elif len(sys.argv) > 1 and sys.argv[1] == "scaffold_module":
        sys.argv.pop(1)
        scaffold_main()
    else:
        scaffold_main()
