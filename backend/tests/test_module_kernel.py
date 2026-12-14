import os
import subprocess
import sys
from pathlib import Path

import pytest

from backend.app import BlueprintSpec, ModuleManifest, ModuleRegistry
from backend.kernel import CommandBus, Money, Result


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
MODULES_ROOT = REPOSITORY_ROOT / "backend" / "modules"


def test_money_uses_decimal_value():
    assert Money("19.10", "eur").amount.as_tuple().exponent == -2


def test_result_error():
    result = Result.fail("NOT_FOUND", "Missing")
    assert not result.is_ok
    assert result.error.code == "NOT_FOUND"


def test_command_bus_dispatches_registered_handler():
    bus = CommandBus()

    class Ping:
        pass

    bus.register(Ping, lambda command: "pong")
    assert bus.execute(Ping()) == "pong"


def test_registry_rejects_cycle():
    def registry():
        return ModuleRegistry(
            (
                ModuleManifest("a", "1.0.0", requires=("b@^1.0.0",)),
                ModuleManifest("b", "1.0.0", requires=("a@^1.0.0",)),
            )
        )

    with pytest.raises(ValueError, match="Cyclic"):
        registry()


def test_registry_rejects_incompatible_version():
    with pytest.raises(ValueError, match="Incompatible"):
        ModuleRegistry(
            (
                ModuleManifest("a", "1.0.0", requires=("b@^2.0.0",)),
                ModuleManifest("b", "1.5.0"),
            )
        )


def test_registry_resolves_required_modules_before_dependents():
    registry = ModuleRegistry(
        (
            ModuleManifest("app", "1.0.0", requires=("core@^1.0.0",)),
            ModuleManifest("core", "1.2.0"),
        )
    )
    assert [manifest.name for manifest in registry.resolve_order()] == [
        "core",
        "app",
    ]


def test_registry_enable_enables_required_modules(tmp_path):
    state_path = tmp_path / "modules-state.yaml"
    registry = ModuleRegistry(
        (
            ModuleManifest("app", "1.0.0", requires=("core@^1.0.0",)),
            ModuleManifest("core", "1.0.0"),
        ),
        state_path=state_path,
    )
    registry.disable("app")
    registry.disable("core")

    registry.enable("app")

    assert registry.is_enabled("core")
    assert registry.is_enabled("app")
    reloaded = ModuleRegistry(
        (
            ModuleManifest("app", "1.0.0", requires=("core@^1.0.0",)),
            ModuleManifest("core", "1.0.0"),
        ),
        state_path=state_path,
    )
    assert reloaded.is_enabled("app")
    assert reloaded.is_enabled("core")

    reloaded.disable("app")
    after_disable = ModuleRegistry(
        (
            ModuleManifest("app", "1.0.0", requires=("core@^1.0.0",)),
            ModuleManifest("core", "1.0.0"),
        ),
        state_path=state_path,
    )
    assert not after_disable.is_enabled("app")
    assert after_disable.is_enabled("core")


def test_registry_rejects_state_with_disabled_required_module(tmp_path):
    state_path = tmp_path / "modules.yaml"
    state_path.write_text("enabled: [app]\n", encoding="utf-8")

    with pytest.raises(ValueError, match="requires disabled module"):
        ModuleRegistry(
            (
                ModuleManifest("app", "1.0.0", requires=("core@^1.0.0",)),
                ModuleManifest("core", "1.0.0"),
            ),
            state_path=state_path,
        )


def test_module_cli_persists_enabled_state(tmp_path):
    state_path = tmp_path / "modules.yaml"
    environment = os.environ | {"ERPSEED_MODULES_STATE": str(state_path)}

    subprocess.run(
        [
            sys.executable,
            "-m",
            "backend.cli",
            "modules",
            "disable",
            "invoicing",
        ],
        check=True,
        capture_output=True,
        text=True,
        env=environment,
    )
    listed_modules = subprocess.run(
        [sys.executable, "-m", "backend.cli", "modules", "list"],
        check=True,
        capture_output=True,
        text=True,
        env=environment,
    )

    assert "invoicing@1.0.0 [disabled]" in listed_modules.stdout


def test_registry_rejects_malformed_dependency_constraint():
    with pytest.raises(ValueError, match="Invalid module dependency"):
        ModuleRegistry(
            (ModuleManifest("app", "1.0.0", requires=("core@^1",)),)
        )


def test_registry_reads_spec_manifest_contract_sections(tmp_path):
    module_dir = tmp_path / "example"
    module_dir.mkdir()
    (module_dir / "manifest.yaml").write_text(
        """name: example
version: 1.0.0
api_version: 1
requires: []
provides:
  ports:
    - ExampleReadPort@1
  events:
    - example.created@1
consumes:
  events:
    - core.ready@1
permissions:
  - example.read
migrations: migrations/
""",
        encoding="utf-8",
    )

    manifest = ModuleRegistry.scan(tmp_path).list()[0]

    assert manifest.api_version == 1
    assert manifest.provides_ports == ("ExampleReadPort@1",)
    assert manifest.provides_events == ("example.created@1",)
    assert manifest.consumes_events == ("core.ready@1",)
    assert manifest.permissions == ("example.read",)
    assert manifest.migrations == "migrations/"


def test_repository_manifests_resolve():
    root = Path(__file__).resolve().parents[2]
    registry = ModuleRegistry.scan(root / "backend" / "modules")
    assert registry.is_enabled("sales")
    assert registry.is_enabled("purchases")
    assert registry.is_enabled("accounting")
    assert registry.is_enabled("invoicing")
    assert registry.is_enabled("maturities")
    assert registry.is_enabled("goods_receipt")
    assert registry.is_enabled("lot")
    assert registry.is_enabled("manufacturing")
    assert registry.is_enabled("mrp")
    assert "inventory@1.0.0" in registry.graph()
    assert "purchases@1.0.0" in registry.graph()
    assert "accounting@1.0.0" in registry.graph()
    assert "invoicing@1.0.0" in registry.graph()
    assert "maturities@1.0.0" in registry.graph()
    assert "goods_receipt@1.0.0" in registry.graph()
    assert "lot@1.0.0" in registry.graph()
    assert "manufacturing@1.0.0" in registry.graph()
    assert "mrp@1.0.0" in registry.graph()


def test_every_module_directory_declares_a_manifest():
    root = Path(__file__).resolve().parents[2]
    modules_dir = root / "backend" / "modules"
    module_names = {
        path.name
        for path in modules_dir.iterdir()
        if path.is_dir() and not path.name.startswith("_")
    }
    manifest_names = {
        path.parent.name for path in modules_dir.glob("*/manifest.yaml")
    }
    assert module_names == manifest_names

    registry = ModuleRegistry.scan(modules_dir)
    for manifest in registry.list():
        assert manifest.version == "1.0.0"
        assert manifest.api_version == 1


def test_module_graph_supports_mermaid_output():
    root = Path(__file__).resolve().parents[2]
    registry = ModuleRegistry.scan(root / "backend" / "modules")
    mermaid = registry.graph(fmt="mermaid")

    assert mermaid.startswith("flowchart TD")
    assert 'sales["sales@1.0.0"]' in mermaid
    assert "products --> sales" in mermaid
    with pytest.raises(ValueError, match="Unsupported graph format"):
        registry.graph(fmt="dot")


def test_module_cli_outputs_mermaid_graph():
    root = Path(__file__).resolve().parents[2]
    result = subprocess.run(
        [sys.executable, "-m", "backend.cli", "modules", "graph", "--format", "mermaid"],
        check=True,
        capture_output=True,
        text=True,
        cwd=root,
    )
    assert result.stdout.startswith("flowchart TD")
    assert "products --> sales" in result.stdout


def test_root_launcher_forwards_modules_command():
    root = Path(__file__).resolve().parents[2]
    result = subprocess.run(
        [sys.executable, "erpseed", "modules", "graph", "--format", "mermaid"],
        check=True,
        capture_output=True,
        text=True,
        cwd=root,
    )
    assert result.stdout.startswith("flowchart TD")
    assert "products --> sales" in result.stdout


def test_manifest_blueprints_are_parsed(tmp_path):
    module_dir = tmp_path / "example"
    module_dir.mkdir()
    (module_dir / "manifest.yaml").write_text(
        """name: example
version: 1.0.0
requires: []
api:
  blueprints:
    - module: backend.modules.example.api.rest_api
      name: example_api
      url_prefix: /api/v1/examples
    - module: backend.modules.example.api.extra
      attribute: extra_blp
""",
        encoding="utf-8",
    )

    manifest = ModuleRegistry.scan(tmp_path).list()[0]

    assert manifest.blueprints == (
        BlueprintSpec(
            "backend.modules.example.api.rest_api",
            name="example_api",
            url_prefix="/api/v1/examples",
        ),
        BlueprintSpec("backend.modules.example.api.extra", attribute="extra_blp"),
    )


def test_registry_rejects_blueprint_outside_module_package():
    with pytest.raises(ValueError, match="outside its package"):
        ModuleRegistry(
            (
                ModuleManifest(
                    "app",
                    "1.0.0",
                    blueprints=(BlueprintSpec("backend.modules.other.api"),),
                ),
            )
        )


def test_registry_rejects_invalid_blueprint_prefix():
    with pytest.raises(ValueError, match="Invalid blueprint url_prefix"):
        ModuleRegistry(
            (
                ModuleManifest(
                    "app",
                    "1.0.0",
                    blueprints=(
                        BlueprintSpec("backend.modules.app.api", url_prefix="api"),
                    ),
                ),
            )
        )


def test_repository_manifests_declare_importable_blueprints():
    import importlib

    registry = ModuleRegistry.scan(MODULES_ROOT)
    specs = registry.blueprints()
    assert len(specs) >= 50
    for spec in specs:
        module = importlib.import_module(spec.module)
        assert hasattr(module, spec.attribute)


def test_registry_loads_blueprints_only_for_enabled_modules(tmp_path):
    state_path = tmp_path / "modules.yaml"
    environment = os.environ | {"ERPSEED_MODULES_STATE": str(state_path)}
    subprocess.run(
        [sys.executable, "-m", "backend.cli", "modules", "disable", "logistics"],
        check=True,
        capture_output=True,
        text=True,
        env=environment,
        cwd=REPOSITORY_ROOT,
    )
    subprocess.run(
        [sys.executable, "-m", "backend.cli", "modules", "disable", "hr"],
        check=True,
        capture_output=True,
        text=True,
        env=environment,
        cwd=REPOSITORY_ROOT,
    )

    script = (
        "from backend import create_app\n"
        "from backend.app.plugin_registry import PluginRegistry\n"
        "app = create_app('sqlite:///:memory:')\n"
        "rules = [str(rule) for rule in app.url_map.iter_rules()]\n"
        "print('logistics', any('logistics' in rule for rule in rules))\n"
        "print('hr', any('/api/v1/hr' in rule for rule in rules))\n"
        "print('sales', any('/api/v1/sales' in rule for rule in rules))\n"
        "print('hr_plugin', 'hr' in PluginRegistry._plugins)\n"
    )
    result = subprocess.run(
        [sys.executable, "-c", script],
        check=True,
        capture_output=True,
        text=True,
        env=environment | {
            "JWT_SECRET_KEY": "test-secret-key-very-long-and-secure-enough"
        },
        cwd=REPOSITORY_ROOT,
    )

    assert "logistics False" in result.stdout
    assert "hr False" in result.stdout
    assert "sales True" in result.stdout
    assert "hr_plugin False" in result.stdout
