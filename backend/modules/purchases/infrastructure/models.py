"""SQLAlchemy persistence models owned by the purchases module."""

import datetime

from backend.core.models.base import BaseModel
from backend.extensions import db


class PurchaseOrder(BaseModel):
    __tablename__ = "purchase_orders"

    tenant_id = db.Column(
        db.Integer, db.ForeignKey("tenants.id"), nullable=False, index=True
    )

    number = db.Column(db.String(50), nullable=False)
    date = db.Column(db.Date, default=datetime.date.today)
    supplier_id = db.Column(db.Integer, db.ForeignKey("soggetti.id"), nullable=False)

    # ERP Best Practices Enhancements
    currency_id = db.Column(db.String(10), default="EUR")
    payment_term_id = db.Column(db.Integer, nullable=True)
    buyer_id = db.Column(db.Integer, nullable=True)
    supplier_reference = db.Column(db.String(100), default="")
    landing_costs = db.Column(db.Float, default=0.0)
    incoterm_id = db.Column(db.Integer, db.ForeignKey("incoterms.id"), nullable=True)
    carrier_id = db.Column(db.Integer, db.ForeignKey("carriers.id"), nullable=True)
    tracking_number = db.Column(db.String(100), nullable=True)
    analytic_account_id = db.Column(db.Integer, nullable=True)

    status = db.Column(db.String(20), default="draft")
    total_amount = db.Column(db.Float, default=0)
    expected_date = db.Column(db.Date)
    notes = db.Column(db.Text)

    tenant = db.relationship(
        "Tenant", backref=db.backref("purchase_orders", lazy="dynamic")
    )
    supplier = db.relationship("Soggetto")
    lines = db.relationship(
        "PurchaseOrderLine", back_populates="order", cascade="all, delete-orphan"
    )

    __table_args__ = (db.Index("ix_purchase_tenant_number", "tenant_id", "number"),)


class PurchaseOrderLine(BaseModel):
    __tablename__ = "purchase_order_lines"

    tenant_id = db.Column(
        db.Integer, db.ForeignKey("tenants.id"), nullable=False, index=True
    )

    order_id = db.Column(
        db.Integer, db.ForeignKey("purchase_orders.id"), nullable=False
    )
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False)
    description = db.Column(db.String(255))
    quantity = db.Column(db.Float, nullable=False)
    unit_price = db.Column(db.Float, nullable=False)
    discount_percent = db.Column(db.Float, default=0.0)
    tax_id = db.Column(db.Integer, nullable=True)
    uom_id = db.Column(db.Integer, nullable=True)
    expected_delivery_date = db.Column(db.Date, nullable=True)
    total_price = db.Column(db.Float, nullable=False)
    quantity_received = db.Column(db.Float, default=0)

    tenant = db.relationship("Tenant")
    order = db.relationship("PurchaseOrder", back_populates="lines")
    product = db.relationship("Product")
