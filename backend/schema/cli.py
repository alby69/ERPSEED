"""Command line interface for canonical schema apply."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from .apply import apply_schema
from .models import SchemaSpec


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="erpseed schema")
    subcommands = parser.add_subparsers(dest="command", required=True)

    apply_parser = subcommands.add_parser("apply", help="Apply a declarative schema")
    apply_parser.add_argument("schema_file", help="YAML schema file")
    apply_parser.add_argument("--mode", choices=("build-time", "runtime"), default="build-time")
    apply_parser.add_argument("--output-dir", help="Artifact output directory")
    apply_parser.add_argument("--project-id", type=int, default=1, help="Project for runtime registration")
    apply_parser.add_argument("--no-write", action="store_true", help="Compile without writing artifacts")
    apply_parser.add_argument("--no-runtime-register", action="store_true", help="Runtime artifacts only; no Builder registration")
    return parser


def main(argv: list[str] | None = None, app=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command != "apply":
        parser.error(f"Unknown command {args.command}")

    schema_path = Path(args.schema_file)
    spec = SchemaSpec.from_yaml_file(schema_path, mode=args.mode)
    output_dir = args.output_dir or (Path("generated") / spec.actual_table_name)

    runtime_app = app
    if args.mode == "runtime" and runtime_app is None and not args.no_runtime_register:
        from backend import create_app

        runtime_app = create_app(os.getenv("DATABASE_URL", "sqlite:///:memory:"))
        runtime_app.config.update(TESTING=True)

    result = apply_schema(
        spec,
        output_dir=output_dir,
        mode=args.mode,
        project_id=args.project_id,
        app=runtime_app,
        register_runtime=not args.no_runtime_register,
        write_output=not args.no_write,
    )
    serializable = {key: value for key, value in result.items() if key != "artifacts"}
    print(json.dumps(serializable, ensure_ascii=False, indent=2, default=str))
    return 0
