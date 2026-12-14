"""Tenant model."""

from sqlalchemy import Column, String, Text
from sqlalchemy.orm import relationship

from backend.core.models.base import BaseModel


class Tenant(BaseModel):
    """Tenant model representing a multi-tenant isolation unit."""

    __tablename__ = "tenants"

    slug = Column(String(80), unique=True, nullable=False, index=True)
    name = Column(String(120), nullable=False)
    description = Column(Text, nullable=True)
    logo = Column(String(255), nullable=True)
    primary_color = Column(String(7), default="#3498db")
    # Relations
    users = relationship(
        "User", back_populates="tenant", lazy="select"
    )

    def __repr__(self):
        return f"<Tenant {self.slug}>"
