"""Project models for the Projects module."""

from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, Table, Text

from backend.core.models.base import BaseModel
from backend.extensions import db

# Association table for project members
project_members = Table(
    "project_members",
    db.metadata,
    Column("user_id", Integer, ForeignKey("users.id"), primary_key=True),
    Column("project_id", Integer, ForeignKey("projects.id"), primary_key=True),
)


class UserRole:
    """User role choices."""
    ADMIN = "admin"
    USER = "user"
    MODERATOR = "moderator"
    choices = [ADMIN, USER, MODERATOR]


class User(UserMixin, BaseModel):
    """User model for authentication and authorization."""

    __tablename__ = "users"

    email = Column(String(120), unique=True, nullable=False, index=True)
    password_hash = Column(Text, nullable=False)
    first_name = Column(String(50), nullable=True)
    last_name = Column(String(50), nullable=True)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    is_verified = Column(Boolean, default=False)
    role = Column(String(20), default="user")
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=True)

    # Relations
    tenant = db.relationship(
        "Tenant", back_populates="users", lazy="select", overlaps="tenant_users"
    )
    projects = db.relationship(
        "Project",
        secondary="project_members",
        back_populates="members",
        lazy="select",
    )

    def __repr__(self):
        return f"<User {self.email}>"

    def set_password(self, password):
        self.password_hash = password  # In production, use proper hashing

    def check_password(self, password):
        # Simplified password check
        return self.password_hash == password


class Project(BaseModel):
    """Project model for managing projects."""

    __tablename__ = "projects"

    name = Column(String(120), nullable=False, index=True)
    description = Column(Text, nullable=True)
    owner_id = Column(Integer, nullable=True)

    # Relations
    owner = db.relationship("User", foreign_keys=[owner_id])
    members = db.relationship(
        "User", secondary="project_members", back_populates="projects", lazy="select"
    )

    def __repr__(self):
        return f"<Project {self.name}>"
