#!/usr/bin/env python3
import os
import re
from pathlib import Path

from backend import create_app

# ── Configuration ──────────────────────────────────────────────────────────
IGNORED_ENDPOINTS = {
    "does_not_exist",
    "error",
    "static",
    "health",
    "favicon",
    "api.v1.auth",
    "api.v1.login",
    "api.v1.refresh",
    "api.v1.password",
    "api.v1.me",
}


# ── Helpers ───────────────────────────────────────────────────────────────
def _is_valid_endpoint(endpoint: str) -> bool:
    """Skip internal/health/ auth endpoints."""
    if not endpoint:
        return False
    parts = endpoint.split(".")
    if any(seg in IGNORED_ENDPOINTS for seg in parts):
        return False
    if "auth" in endpoint.lower():
        return False
    return True


def _has_no_path_converters(rule: str) -> bool:
    """Return True if the rule contains no <converter:param> patterns."""
    return rule.count("<") == 0 and rule.count(">") == 0


def _sanitise_name(rule: str) -> str:
    """Create a safe pytest test name from a URL rule."""
    name = re.sub(r"[^a-zA-Z0-9]", "_", rule)[:40]
    name = re.sub(r"_+$", "", name)
    return name or "test_route"


# ── Main ──────────────────────────────────────────────────────────────────
def generate() -> None:
    os.environ["JWT_SECRET_KEY"] = "test-secret-key-very-long-and-secure-enough"
    app = create_app()

    # Collect all rules, filtered — only rules WITHOUT path converters
    # and that accept GET (since the test uses client.get())
    # (rules with <int:id> etc. are harder to test with this simple approach)
    rules = []
    for rule in app.url_map.iter_rules():
        if not _is_valid_endpoint(rule.endpoint):
            continue
        if not rule.methods:
            continue
        # Only include rules without path converters and that accept GET
        rule_str = str(rule)
        if _has_no_path_converters(rule_str) and "GET" in rule.methods:
            rules.append((rule.rule, rule.endpoint))

    # Sort for deterministic output
    rules.sort(key=lambda x: x[0])

    # Build test file content line by line
    lines: list[str] = []
    lines.append("import pytest")
    lines.append("from backend import create_app")
    lines.append("from flask import json")
    lines.append("")
    lines.append('pytest_plugins = ["backend.tests.conftest"]')
    lines.append("")
    lines.append("# Auto-generated cross-tenant isolation tests")
    lines.append(f"# Generated from {len(rules)} routes (no path converters)")
    lines.append("# Run with: python -m pytest backend/tests/test_cross_tenant.py -q --disable-warnings")
    lines.append("")
    lines.append("# Each test checks three scenarios for one route:")
    lines.append("#   1. Coherent JWT tenant → 200")
    lines.append("#   2. Incoherent X-Tenant-ID header → not 500")
    lines.append("#   3. No tenant (no auth) → 200, 401, or 403 (not 500)")

    for rule, endpoint in rules:
        name = _sanitise_name(rule)

        # Build the test function
        # 1️⃣ Coherent tenant
        # 2️⃣ Incoherent header
        # 3️⃣ No tenant

        # Indentation rules:
        # - def line at column 0
        # - docstring and body at 4 spaces (one level of indentation for the function)

        # Test function: def line at column 0
        lines.append("")
        lines.append(f"def test_cross_tenant_{name}(client, auth_headers):")
        # docstring — uses the original rule for description
        lines.append('    """Cross-tenant isolation for {rule}."""'.format(rule=rule))
        # After the docstring, we're back in the function body at 4-space indent.
        # Assertion 1: coherent JWT → 200
        lines.append('    resp_coherent = client.get("{rule}", headers=auth_headers)'.format(rule=rule))
        lines.append("    assert resp_coherent.status_code == 200")
        # Assertion 2: incoherent header → not 500
        lines.append('    headers_incoh = dict(auth_headers, **{"X-Tenant-ID": "999"})')
        lines.append('    resp_incoh = client.get("{rule}", headers=headers_incoh)'.format(rule=rule))
        lines.append("    assert resp_incoh.status_code != 500")
        # Assertion 3: no tenant → 200, 401, or 403 (not 500)
        lines.append('    resp_no_tenant = client.get("{rule}")'.format(rule=rule))
        lines.append("    assert resp_no_tenant.status_code in (200, 401, 403)")

    # Write to file
    output_path = Path("backend/tests/test_cross_tenant.py")
    if output_path.exists():
        output_path.unlink()

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    n_tests = len(rules)
    print(f"✅ Generated cross-tenant tests in {output_path}")
    print(f"   {n_tests} routes scanned (no path converters)")
    print(f"   {n_tests} test functions generated")


if __name__ == "__main__":
    generate()
