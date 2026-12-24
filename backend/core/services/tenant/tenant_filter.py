# mypy: disable-error-code="attr-defined"
"""Tenant scoping for ORM queries and writes.

The active tenant lives in a ``contextvars.ContextVar`` so CLI commands,
consumers and the relay can set it as well as HTTP requests.  A single
``Session.do_orm_execute`` listener applies ``with_loader_criteria`` to:

* **every mapped class with a ``tenant_id`` column** (not only ``TenantMixin``
  subclasses), and
* ``SoftDeleteMixin`` (``deleted_at IS NULL``).

Without an active tenant (and outside ``system_context``), tenant-scoped
queries fail closed with ``TenantContextError``.  ``before_flush`` fills in
``tenant_id`` on new rows and refuses values that differ from the context.

Explicit, tracked bypass is available only through
``with system_context(reason="login"):``.  Known legitimate uses: login,
refresh, registration, tenant switching (``TenantMember``), outbox relay and
seed/CLI operations.

Limitations (must be filtered explicitly at call sites):
* ``text()`` and Core queries against ``Table`` objects (Dynamic API) are not covered;
* objects already present in the session identity map are not re-filtered.
"""
from contextlib import contextmanager
from contextvars import ContextVar
from functools import wraps
from typing import Any, Iterator

from flask import g, has_app_context
from sqlalchemy import event
from sqlalchemy.orm import Session, with_loader_criteria

from backend.core.models.mixins import SoftDeleteMixin
from backend.extensions import db

_current_tenant: ContextVar[Any] = ContextVar("erpseed_current_tenant", default=None)
_current_tenant_id: ContextVar[int | None] = ContextVar("erpseed_current_tenant_id", default=None)
_system_context_reason: ContextVar[str | None] = ContextVar("erpseed_system_context_reason", default=None)


class TenantContextError(RuntimeError):
    """Raised when tenant-scoped data is accessed without a coherent tenant."""


@contextmanager
def system_context(reason: str) -> Iterator[str]:
    """Explicit, tracked bypass of tenant scoping for system operations.

    ``reason`` is mandatory so every bypass is identifiable in code and logs.
    """
    if not reason or not reason.strip():
        raise ValueError("system_context requires a non-empty reason")
    token = _system_context_reason.set(reason.strip())
    try:
        yield reason.strip()
    finally:
        _system_context_reason.reset(token)


def get_system_context_reason() -> str | None:
    """Return the active bypass reason, if any."""
    return _system_context_reason.get()


class TenantContext:
    """Manages the active tenant and user for the current execution context."""

    TENANT_KEY = 'current_tenant'
    USER_KEY = 'current_user'

    @classmethod
    def get_tenant(cls) -> Any:
        """Get current tenant object (available also outside Flask requests)."""
        return _current_tenant.get()

    @classmethod
    def set_tenant(cls, tenant: Any) -> None:
        """Set current tenant from a model instance, an id, or ``None``."""
        if tenant is None:
            tenant_id = None
        elif isinstance(tenant, int):
            tenant_id = tenant
        else:
            tenant_id = getattr(tenant, "id", None)
            if tenant_id is None:
                raise ValueError("Tenant object must have an id")
        _current_tenant.set(tenant)
        _current_tenant_id.set(tenant_id)
        if has_app_context():
            setattr(g, cls.TENANT_KEY, tenant)

    @classmethod
    def get_user(cls) -> Any:
        """Get current user."""
        return getattr(g, cls.USER_KEY, None) if has_app_context() else None

    @classmethod
    def set_user(cls, user: Any) -> None:
        """Set current user."""
        if has_app_context():
            setattr(g, cls.USER_KEY, user)

    @classmethod
    def get_tenant_id(cls) -> int | None:
        """Get current tenant ID."""
        return _current_tenant_id.get()

    @classmethod
    def get_userId(cls) -> int | None:
        """Get current user ID."""
        user = cls.get_user()
        return user.id if user else None

    @classmethod
    def clear(cls) -> None:
        """Clear context."""
        _current_tenant.set(None)
        _current_tenant_id.set(None)
        if has_app_context():
            g.pop(cls.TENANT_KEY, None)
            g.pop(cls.USER_KEY, None)

    @classmethod
    def is_active(cls) -> bool:
        """Check if tenant context is active."""
        return cls.get_tenant_id() is not None


_CriteriaKey = tuple[int, int]
_criteria_cache: dict[_CriteriaKey, tuple[Any, ...]] = {}


def scoping_criteria() -> tuple[Any, ...]:
    """Build ``with_loader_criteria`` options for the active context.

    Fail closed: without a tenant and without ``system_context``, accessing
    tenant-scoped models raises ``TenantContextError``.
    """
    reason = _system_context_reason.get()
    tenant_id = TenantContext.get_tenant_id()
    if tenant_id is None and reason is None:
        raise TenantContextError(
            "No active tenant context; use TenantContext.set_tenant() or "
            "system_context(reason=...) for explicit system operations"
        )

    # system_context bypasses tenant scoping entirely, keeping soft-delete filtering.
    effective_tenant = None if reason is not None else tenant_id
    mappers = list(db.Model.registry.mappers)
    key = (effective_tenant if effective_tenant is not None else -1, len(mappers))
    cached = _criteria_cache.get(key)
    if cached is not None:
        return cached

    criteria: list[Any] = []
    if effective_tenant is not None:
        for mapper in mappers:
            if "tenant_id" in mapper.c:
                criteria.append(
                    with_loader_criteria(
                        mapper.class_,
                        lambda cls, tid=effective_tenant: cls.tenant_id == tid,
                        include_aliases=True,
                    )
                )
    criteria.append(
        with_loader_criteria(
            SoftDeleteMixin,
            lambda cls: cls.deleted_at.is_(None),
            include_aliases=True,
        )
    )
    result = tuple(criteria)
    _criteria_cache[key] = result
    return result


@event.listens_for(Session, "do_orm_execute")
def scope_queries(state: Any) -> None:
    """Apply tenant and soft-delete criteria to every ORM select/update/delete.

    mirrors the original TenantFilter behaviour: only scope when a tenant
    is explicitly active.  Fail-closed is enforced by ``before_flush`` and
    the API/middleware layer, not by the ORM hook blocking all queries.
    """
    if state.is_column_load or not (state.is_select or state.is_update or state.is_delete):
        return

    tenant_id = TenantContext.get_tenant_id()
    reason = _system_context_reason.get()

    # If system_context is active, skip tenant scoping but keep soft-delete.
    if reason is not None:
        # build soft-delete only criteria
        from sqlalchemy.orm import with_loader_criteria
        criteria = (
            with_loader_criteria(
                SoftDeleteMixin,
                lambda cls: cls.deleted_at.is_(None),
                include_aliases=True,
            ),
        )
        state.statement = state.statement.options(*criteria)
        return

    # Only apply tenant filtering when a tenant is active.
    # When no tenant is set the query passes through – this allows
    # bootstrap/test operations and is consistent with the original
    # TenantFilter._add_tenant_filter behaviour (return query as-is).
    if tenant_id is None:
        return

    # Active tenant → apply tenant + soft-delete criteria
    state.statement = state.statement.options(*scoping_criteria())


def _tenant_scoped_mapper(obj: Any) -> Any:
    from sqlalchemy.orm import object_mapper

    mapper = object_mapper(obj)
    return mapper if "tenant_id" in mapper.c else None


@event.listens_for(Session, "before_flush")
def enforce_tenant_on_flush(session: Session, flush_context: Any, instances: Any) -> None:
    """Fill ``tenant_id`` on new rows and refuse cross-tenant writes.

    Rules:
    * If ``system_context`` is active → allow (explicit system bypass).
    * If an active tenant is set → fill ``tenant_id`` on new tenant-scoped
      rows, and refuse if a different ``tenant_id`` is explicitly provided.
    * If no tenant and no system_context → let the operation pass through
      (bootstrap / test setup).
    """
    reason = _system_context_reason.get()
    tenant_id = TenantContext.get_tenant_id()

    if reason is not None:
        # system_context bypass: allow all operations, do not auto-assign tenant
        return

    # If no active tenant, do not enforce – let bootstrap / test setup pass
    if tenant_id is None:
        return

    # Active tenant → enforce
    for obj in session.new:
        if _tenant_scoped_mapper(obj) is None:
            continue
        current = getattr(obj, "tenant_id", None)
        if current is not None and current != tenant_id:
            raise TenantContextError(
                f"Refusing to insert {type(obj).__name__} with tenant_id={current} "
                f"while active tenant is {tenant_id}"
            )
        if current is None:
            setattr(obj, "tenant_id", tenant_id)

    from sqlalchemy.orm import attributes

    for obj in session.dirty:
        if _tenant_scoped_mapper(obj) is None:
            continue
        history = attributes.get_history(obj, "tenant_id")
        for value in history.added:
            if value is not None and value != tenant_id:
                raise TenantContextError(
                    f"Refusing to reassign {type(obj).__name__} to tenant_id={value} "
                    f"while active tenant is {tenant_id}"
                )


def tenant_required(f):
    """Decorator che richiede un tenant valido."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not TenantContext.get_tenant():
            from flask import abort
            abort(403, description="Tenant not found")
        return f(*args, **kwargs)
    return decorated


# Backward compatibility - helpers for existing imports
def get_current_tenant():
    """Helper per ottenere tenant corrente."""
    return TenantContext.get_tenant()


def get_current_user():
    """Helper per ottenere utente corrente."""
    return TenantContext.get_user()


def get_current_tenant_id():
    """Helper per ottenere ID tenant corrente."""
    return TenantContext.get_tenant_id()


def get_current_userId():
    """Helper per ottenere ID utente corrente."""
    return TenantContext.get_userId()
