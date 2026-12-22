# mypy: disable-error-code="arg-type"
import os
import re
import tempfile
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path

import yaml

NAME_RE = re.compile(r"^[a-z][a-z0-9_]*$")
VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")
CONSTRAINT_RE = re.compile(r"^(?:\*|\^?\d+\.\d+\.\d+)$")
IMPORT_PATH_RE = re.compile(r"^backend(?:\.[A-Za-z_][A-Za-z0-9_]*)+$")
ATTRIBUTE_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


@dataclass(frozen=True)
class BlueprintSpec:
    """A Flask blueprint declared by a module manifest and loaded by the registry."""

    module: str
    attribute: str = "blp"
    name: str | None = None
    url_prefix: str | None = None


@dataclass(frozen=True)
class ModuleManifest:
    name: str
    version: str
    api_version: int = 1
    requires: tuple[str, ...] = ()
    optional: tuple[str, ...] = ()
    provides_ports: tuple[str, ...] = ()
    provides_events: tuple[str, ...] = ()
    consumes_events: tuple[str, ...] = ()
    permissions: tuple[str, ...] = ()
    migrations: str | None = None
    blueprints: tuple[BlueprintSpec, ...] = ()
    path: Path | None = field(default=None, compare=False)


class ModuleRegistry:
    def __init__(
        self,
        manifests: Iterable[ModuleManifest] = (),
        state_path: Path | None = None,
    ):
        manifest_list = tuple(manifests)
        self._modules = {manifest.name: manifest for manifest in manifest_list}
        if len(self._modules) != len(manifest_list):
            raise ValueError("Duplicate module names in registry")
        self._state_path = state_path
        self._enabled = self._load_enabled()
        self.validate()
        self._validate_enabled(self._enabled)

    @classmethod
    def scan(cls, modules_dir: Path, state_path: Path | None = None):
        manifests = []
        for manifest_path in sorted(modules_dir.glob("*/manifest.yaml")):
            data = yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError(f"Invalid module manifest: {manifest_path}")
            if data.get("name") != manifest_path.parent.name:
                raise ValueError(
                    f"Manifest name must match its directory: {manifest_path}"
                )
            provides = cls._contract_section(data, "provides")
            consumes = cls._contract_section(data, "consumes")
            manifests.append(
                ModuleManifest(
                    name=data.get("name"),
                    version=data.get("version"),
                    api_version=data.get("api_version", 1),
                    requires=cls._string_list(data, "requires"),
                    optional=cls._string_list(data, "optional"),
                    provides_ports=provides.get("ports", ()),
                    provides_events=provides.get("events", ()),
                    consumes_events=consumes.get("events", ()),
                    permissions=cls._string_list(data, "permissions"),
                    migrations=data.get("migrations"),
                    blueprints=cls._blueprints(data),
                    path=manifest_path,
                )
            )
        return cls(manifests, state_path=state_path)

    def _load_enabled(self):
        if self._state_path is None or not self._state_path.exists():
            return set(self._modules)

        data = yaml.safe_load(self._state_path.read_text(encoding="utf-8"))
        if (
            not isinstance(data, dict)
            or set(data) != {"enabled"}
            or not isinstance(data["enabled"], list)
            or any(not isinstance(name, str) for name in data["enabled"])
        ):
            raise ValueError(f"Invalid module state file: {self._state_path}")
        enabled = set(data["enabled"])
        if len(enabled) != len(data["enabled"]):
            raise ValueError(f"Duplicate modules in state file: {self._state_path}")
        unknown = enabled - self._modules.keys()
        if unknown:
            raise ValueError(
                f"Unknown modules in state file '{self._state_path}': "
                f"{sorted(unknown)}"
            )
        return enabled

    def _validate_enabled(self, enabled: set[str]):
        for name in enabled:
            for dependency in self._modules[name].requires:
                required_name, _ = self._dependency_parts(dependency)
                if required_name not in enabled:
                    raise ValueError(
                        f"Enabled module '{name}' requires disabled module "
                        f"'{required_name}'"
                    )

    def _save_enabled(self, enabled: set[str]):
        if self._state_path is None:
            return

        self._state_path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self._state_path.parent,
                prefix=f".{self._state_path.name}.",
                suffix=".tmp",
                delete=False,
            ) as state_file:
                temporary_path = Path(state_file.name)
                yaml.safe_dump(
                    {"enabled": sorted(enabled)},
                    state_file,
                    sort_keys=False,
                )
                state_file.flush()
                os.fsync(state_file.fileno())
            os.replace(temporary_path, self._state_path)
        except OSError:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)
            raise

    @staticmethod
    def _string_list(data: dict, key: str):
        value = data.get(key, [])
        if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
            raise ValueError(f"Manifest field '{key}' must be a list of strings")
        return tuple(value)

    @classmethod
    def _contract_section(cls, data: dict, key: str):
        value = data.get(key, {})
        if isinstance(value, list):
            # Accept the original flat format while manifests migrate to SPEC-01.
            return {"events": cls._string_list(data, key)}
        if not isinstance(value, dict):
            raise ValueError(f"Manifest field '{key}' must be a mapping")
        if any(section not in ("ports", "events") for section in value):
            raise ValueError(f"Manifest field '{key}' has an unsupported section")
        return {
            section: cls._string_list(value, section)
            for section in ("ports", "events")
        }

    @classmethod
    def _blueprints(cls, data: dict) -> tuple[BlueprintSpec, ...]:
        value = data.get("api", {})
        if not isinstance(value, dict):
            raise ValueError("Manifest field 'api' must be a mapping")
        if any(section != "blueprints" for section in value):
            raise ValueError("Manifest field 'api' has an unsupported section")
        items = value.get("blueprints", [])
        if not isinstance(items, list):
            raise ValueError("Manifest field 'api.blueprints' must be a list")
        return tuple(cls._blueprint_spec(item) for item in items)

    @classmethod
    def _blueprint_spec(cls, item: dict) -> BlueprintSpec:
        if not isinstance(item, dict):
            raise ValueError("Manifest blueprint entries must be mappings")
        if any(
            key not in ("module", "attribute", "name", "url_prefix") for key in item
        ):
            raise ValueError("Manifest blueprint entry has an unsupported field")

        module = item.get("module")
        attribute = item.get("attribute", "blp")
        name = item.get("name")
        url_prefix = item.get("url_prefix")
        if not isinstance(module, str):
            raise ValueError(f"Invalid blueprint import path '{module}'")
        if not isinstance(attribute, str):
            raise ValueError(f"Invalid blueprint attribute '{attribute}'")
        if name is not None and not isinstance(name, str):
            raise ValueError(f"Invalid blueprint name '{name}'")
        if url_prefix is not None and not isinstance(url_prefix, str):
            raise ValueError(f"Invalid blueprint url_prefix '{url_prefix}'")
        spec = BlueprintSpec(
            module=module,
            attribute=attribute,
            name=name,
            url_prefix=url_prefix,
        )
        cls._validate_blueprint(spec)
        return spec

    @staticmethod
    def _validate_blueprint(blueprint: BlueprintSpec) -> None:
        if not IMPORT_PATH_RE.fullmatch(blueprint.module):
            raise ValueError(f"Invalid blueprint import path '{blueprint.module}'")
        if not ATTRIBUTE_RE.fullmatch(blueprint.attribute):
            raise ValueError(f"Invalid blueprint attribute '{blueprint.attribute}'")
        if blueprint.name is not None and not NAME_RE.fullmatch(blueprint.name):
            raise ValueError(f"Invalid blueprint name '{blueprint.name}'")
        url_prefix = blueprint.url_prefix
        if url_prefix is not None and not (
            url_prefix.startswith("/") and not url_prefix.endswith("/")
        ):
            raise ValueError(f"Invalid blueprint url_prefix '{url_prefix}'")

    def validate(self):
        for manifest in self._modules.values():
            if not isinstance(manifest.name, str) or not NAME_RE.fullmatch(manifest.name):
                raise ValueError(f"Invalid module name '{manifest.name}'")
            if not isinstance(manifest.version, str) or not VERSION_RE.fullmatch(
                manifest.version
            ):
                raise ValueError(
                    f"Invalid version '{manifest.version}' for module '{manifest.name}'"
                )
            if (
                not isinstance(manifest.api_version, int)
                or isinstance(manifest.api_version, bool)
                or manifest.api_version < 1
            ):
                raise ValueError(
                    f"Invalid api_version for module '{manifest.name}'"
                )
            if manifest.migrations is not None and not isinstance(
                manifest.migrations, str
            ):
                raise ValueError(
                    f"Invalid migrations path for module '{manifest.name}'"
                )
            owned_prefix = f"backend.modules.{manifest.name}."
            for blueprint in manifest.blueprints:
                self._validate_blueprint(blueprint)
                if not blueprint.module.startswith(owned_prefix):
                    raise ValueError(
                        f"Module '{manifest.name}' cannot register blueprint "
                        f"outside its package: '{blueprint.module}'"
                    )

        missing = []
        for manifest in self._modules.values():
            for dependency in manifest.requires:
                name, constraint = self._dependency_parts(dependency)
                dependency_manifest = self._modules.get(name)
                if dependency_manifest is None:
                    missing.append((manifest.name, dependency))
                elif not self._version_matches(dependency_manifest.version, constraint):
                    raise ValueError(
                        f"Incompatible version for '{manifest.name}': "
                        f"{dependency} resolved to {dependency_manifest.version}"
                    )
            for dependency in manifest.optional:
                name, constraint = self._dependency_parts(dependency)
                dependency_manifest = self._modules.get(name)
                if dependency_manifest and not self._version_matches(
                    dependency_manifest.version, constraint
                ):
                    raise ValueError(
                        f"Incompatible optional version for '{manifest.name}': "
                        f"{dependency} resolved to {dependency_manifest.version}"
                    )
        if missing:
            raise ValueError(f"Missing required module dependencies: {missing}")

        self.resolve_order()

    @staticmethod
    def _dependency_parts(dependency: str):
        if not isinstance(dependency, str):
            raise ValueError(f"Invalid module dependency '{dependency}'")
        name, separator, constraint = dependency.partition("@")
        if not NAME_RE.fullmatch(name) or (
            separator and not CONSTRAINT_RE.fullmatch(constraint)
        ):
            raise ValueError(f"Invalid module dependency '{dependency}'")
        return name, constraint if separator else "*"

    @staticmethod
    def _version_matches(version: str, constraint: str):
        if constraint in ("", "*"):
            return True
        if not CONSTRAINT_RE.fullmatch(constraint):
            return False
        if not constraint.startswith("^"):
            return version == constraint

        required = tuple(map(int, constraint[1:].split(".")))
        actual = tuple(map(int, version.split(".")))
        if required[0] > 0:
            return actual[0] == required[0] and actual >= required
        if required[1] > 0:
            return actual[:2] == required[:2] and actual >= required
        return actual[:3] == required[:3]

    def resolve_order(self):
        ordered = []
        visited = set()
        visiting = set()

        def visit(name):
            if name in visiting:
                raise ValueError(f"Cyclic module dependency detected at '{name}'")
            if name in visited:
                return
            visiting.add(name)
            dependencies = sorted(
                self._dependency_parts(item)[0]
                for item in self._modules[name].requires
            )
            for dependency in dependencies:
                visit(dependency)
            visiting.remove(name)
            visited.add(name)
            ordered.append(self._modules[name])

        for name in sorted(self._modules):
            visit(name)
        return tuple(ordered)

    def list(self):
        return sorted(self._modules.values(), key=lambda item: item.name)

    def enable(self, name: str):
        if name not in self._modules:
            raise KeyError(f"Unknown module '{name}'")
        enabled = set(self._enabled)

        def add_with_dependencies(module_name):
            if module_name in enabled:
                return
            enabled.add(module_name)
            for dependency in self._modules[module_name].requires:
                required_name, _ = self._dependency_parts(dependency)
                add_with_dependencies(required_name)

        add_with_dependencies(name)
        self._save_enabled(enabled)
        self._enabled = enabled

    def disable(self, name: str):
        if name not in self._modules:
            raise KeyError(f"Unknown module '{name}'")
        for manifest in self._modules.values():
            required = {
                self._dependency_parts(dependency)[0]
                for dependency in manifest.requires
            }
            if name in required and manifest.name in self._enabled:
                raise ValueError(
                    f"Cannot disable '{name}' because '{manifest.name}' requires it"
                )
        enabled = self._enabled - {name}
        self._save_enabled(enabled)
        self._enabled = enabled

    def is_enabled(self, name: str):
        return name in self._enabled

    def enabled_manifests(self):
        return tuple(
            manifest
            for manifest in self.resolve_order()
            if manifest.name in self._enabled
        )

    def enabled_names(self):
        return tuple(manifest.name for manifest in self.enabled_manifests())

    def blueprints(self):
        return tuple(
            blueprint
            for manifest in self.enabled_manifests()
            for blueprint in manifest.blueprints
        )

    def graph(self, fmt: str = "text"):
        if fmt == "text":
            lines = []
            for manifest in self.resolve_order():
                dependencies = ", ".join(manifest.requires) or "-"
                lines.append(f"{manifest.name}@{manifest.version} -> {dependencies}")
            return "\n".join(lines)
        if fmt == "mermaid":
            ordered = self.resolve_order()
            lines = ["flowchart TD"]
            for manifest in ordered:
                lines.append(
                    f'    {manifest.name}["{manifest.name}@{manifest.version}"]'
                )
            for manifest in ordered:
                for dependency in manifest.requires:
                    required_name, _ = self._dependency_parts(dependency)
                    lines.append(f"    {required_name} --> {manifest.name}")
            return "\n".join(lines)
        raise ValueError(f"Unsupported graph format '{fmt}'")
