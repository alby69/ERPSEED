"""
CRM Commands - Command classes for CRM Agent.
"""
from dataclasses import dataclass, field
from typing import Any, Dict, Optional

from backend.core import capability
from backend.shared.commands import CreateCommand


@capability(
    name="create_lead",
    description="Create a new lead in the CRM.",
    agent="SalesAgent",
    category="crm"
)
@dataclass
class CreateLeadCommand(CreateCommand):
    first_name: str = ""
    last_name: str = ""
    company: str | None = None
    email: str | None = None
    phone: str | None = None
    source: str | None = None
    status: str = "new"
    notes: str | None = None
    assigned_to: int | None = None

@capability(
    name="create_opportunity",
    description="Create a new sales opportunity in the CRM.",
    agent="SalesAgent",
    category="crm"
)
@dataclass
class CreateOpportunityCommand(CreateCommand):
    name: str = ""
    lead_id: int | None = None
    party_id: int | None = None
    expected_revenue: float = 0.0
    probability: int = 0
    stage: str = "qualification"
    expected_close_date: str | None = None
    notes: str | None = None
    assigned_to: int | None = None
