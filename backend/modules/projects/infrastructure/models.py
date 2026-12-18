"""
Project Model
-------------
Represents a project container within a tenant.
Projects group dynamic models (SysModel) and have their own visual theme
and member access list.
"""
from backend.core.models.base import BaseModel
from backend.extensions import db

project_members = db.Table(
    "project_members",
    db.Column("userId", db.Integer, db.ForeignKey("users.id"), primary_key=True),
    db.Column("projectId", db.Integer, db.ForeignKey("projects.id"), primary_key=True),
)


class Project(BaseModel):
    """
    Represents a Project or application instance created with the Builder.
    Each project is a container for a set of models (SysModel).
    """

    __tablename__ = "projects"
    name = db.Column(
        db.String(80),
        unique=True,
        nullable=False,
        comment="Internal project name (e.g., 'fleet_management')",
    )
    title = db.Column(
        db.String(120), nullable=False, comment="Display title for the project"
    )
    description = db.Column(db.Text)
    version = db.Column(db.String(20), default="1.0.0", comment="Project version")
    owner_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    primary_color = db.Column(db.String(20), default="#1677ff")
    border_radius = db.Column(db.Integer, default=6)
    theme_mode = db.Column(db.String(20), default="light")

    models = db.relationship(
        "SysModel",
        back_populates="project",
        lazy="dynamic",
        cascade="all, delete-orphan",
    )
    owner = db.relationship("User")
    members = db.relationship(
        "User", secondary=project_members, back_populates="projects", lazy="dynamic"
    )
    # user_memberships relationship removed to avoid
    # circular dependency with TenantMember class. Use direct database queries
    # instead, as per the multi-tenant architecture design.
    # user_memberships = db.relationship(
    #     "TenantMember",
    #     secondary=project_members,
    #     primaryjoin="Project.id == project_members.c.projectId",
    #     secondaryjoin="TenantMember.userId == project_members.c.userId",
    #     viewonly=True,
    # )

    def __repr__(self):
        return f"<Project {self.name}>"
