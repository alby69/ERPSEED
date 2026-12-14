"""
Tests for Capability Registry and AgentMesh integration.
"""

from backend.core.events.capabilities import capability_registry, Capability
from backend.shared.commands import CreateCommand
from dataclasses import dataclass

@dataclass
class TestAgentCommand(CreateCommand):
    name: str = ""
    value: int = 0

def test_capability_registration():
    """Test registering a capability."""
    capability_registry.register(
        name="test_capability",
        description="A test capability",
        command_class=TestAgentCommand,
        agent_name="TestAgent"
    )

    cap = capability_registry.get_capability("test_capability")
    assert cap is not None
    assert cap.name == "test_capability"
    assert cap.agent_name == "TestAgent"
    assert cap.input_schema["properties"]["name"]["type"] == "string"
    assert cap.input_schema["properties"]["value"]["type"] == "integer"

def test_capability_manifest_api(client, auth_headers):
    """Test the manifest API endpoint."""
    capability_registry.register(
        name="manifest_test",
        description="Testing manifest",
        command_class=TestAgentCommand,
        agent_name="ManifestAgent"
    )

    response = client.get("/api/v1/ai/capabilities/", headers=auth_headers)
    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True

    agents = [a["agent"] for a in data["manifest"]]
    assert "ManifestAgent" in agents

    # Find ManifestAgent in the manifest
    agent_info = next(a for a in data["manifest"] if a["agent"] == "ManifestAgent")
    assert any(c["name"] == "manifest_test" for c in agent_info["capabilities"])

def test_agent_specific_capabilities_api(client, auth_headers):
    """Test the agent-specific capabilities API endpoint."""
    capability_registry.register(
        name="specific_test",
        description="Testing specific",
        command_class=TestAgentCommand,
        agent_name="SpecificAgent"
    )

    response = client.get("/api/v1/ai/capabilities/SpecificAgent", headers=auth_headers)
    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True
    assert data["agent"] == "SpecificAgent"
    assert len(data["capabilities"]) >= 1
    assert data["capabilities"][0]["name"] == "specific_test"
