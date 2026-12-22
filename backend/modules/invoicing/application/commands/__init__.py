# mypy: disable-error-code="valid-type"
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import List, Optional


@dataclass
class CreateInvoiceFromSalesOrderCommand:
    tenant_id: int = 0
    sales_order_id: int = 0
    user_id: int | None = None
    date: date | None = None
    due_date: date | None = None
    description: str = ""
    notes: str = ""


@dataclass
class CreateInvoiceCommand:
    tenant_id: int = 0
    party_id: int = 0
    sales_order_id: int | None = None
    date: date | None = None
    due_date: date | None = None
    description: str = ""
    notes: str = ""
    lines: list[dict] = field(default_factory=list)
    user_id: int | None = None

    @classmethod
    def from_dict(cls, data: dict) -> "CreateInvoiceCommand":
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


@dataclass
class UpdateInvoiceCommand:
    entity_id: int = 0
    tenant_id: int = 0
    date: date | None = None
    due_date: date | None = None
    description: str | None = None
    notes: str | None = None
    lines: list[dict] | None = None

    @classmethod
    def from_dict(cls, data: dict) -> "UpdateInvoiceCommand":
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


@dataclass
class IssueInvoiceCommand:
    entity_id: int = 0
    tenant_id: int = 0
    user_id: int | None = None

    @classmethod
    def from_dict(cls, data: dict) -> "IssueInvoiceCommand":
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


@dataclass
class CancelInvoiceCommand:
    entity_id: int = 0
    tenant_id: int = 0
    reason: str = ""

    @classmethod
    def from_dict(cls, data: dict) -> "CancelInvoiceCommand":
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


@dataclass
class PayInvoiceCommand:
    entity_id: int = 0
    tenant_id: int = 0
    amount: float = 0.0
    payment_date: date | None = None

    @classmethod
    def from_dict(cls, data: dict) -> "PayInvoiceCommand":
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


@dataclass
class GetInvoiceCommand:
    entity_id: int = 0
    tenant_id: int = 0

    @classmethod
    def from_dict(cls, data: dict) -> "GetInvoiceCommand":
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


@dataclass
class ListInvoicesCommand:
    tenant_id: int = 0
    status: str | None = None
    party_id: int | None = None
    search: str | None = None
    page: int = 1
    per_page: int = 20

    @classmethod
    def from_dict(cls, data: dict) -> "ListInvoicesCommand":
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})
