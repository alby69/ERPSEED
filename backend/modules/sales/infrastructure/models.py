"""SQLAlchemy persistence models owned by the sales module."""

import datetime

from backend.core.models.base import BaseModel
from backend.extensions import db


class SalesOrder(BaseModel):
    __tablename__ = "sales_orders"

    tenant_id = db.Column(
        db.Integer, db.ForeignKey("tenants.id"), nullable=False, index=True
    )

    number = db.Column(db.String(50), nullable=False)
    date = db.Column(db.Date, default=datetime.date.today)
    customer_id = db.Column(db.Integer, db.ForeignKey("soggetti.id"), nullable=False)

    # ERP Best Practices Enhancements
    pricelist_id = db.Column(db.Integer, nullable=True)
    currency_id = db.Column(db.String(10), default="EUR")
    payment_term_id = db.Column(db.Integer, nullable=True)
    billing_address_id = db.Column(db.Integer, nullable=True)
    shipping_address_id = db.Column(db.Integer, nullable=True)
    salesperson_id = db.Column(db.Integer, nullable=True)
    customer_reference = db.Column(db.String(100), default="")
    warehouse_id = db.Column(db.Integer, nullable=True)
    incoterm_id = db.Column(db.Integer, db.ForeignKey("incoterms.id"), nullable=True)
    carrier_id = db.Column(db.Integer, db.ForeignKey("carriers.id"), nullable=True)
    tracking_number = db.Column(db.String(100), nullable=True)
    analytic_account_id = db.Column(db.Integer, nullable=True)

    status = db.Column(db.String(20), default="draft")
    type = db.Column(db.String(20), default="order")  # order, quote, delivery_note
    expiry_date = db.Column(db.Date, nullable=True)  # for quotes
    total_amount = db.Column(db.Numeric(12, 2), default=0)
    notes = db.Column(db.Text)

    tenant = db.relationship(
        "Tenant", backref=db.backref("sales_orders", lazy="dynamic")
    )
    customer = db.relationship("Soggetto")
    lines = db.relationship(
        "SalesOrderLine", back_populates="order", cascade="all, delete-orphan"
    )

    __table_args__ = (db.Index("ix_order_tenant_number", "tenant_id", "number"),)


class SalesOrderLine(BaseModel):
    __tablename__ = "sales_order_lines"

    tenant_id = db.Column(
        db.Integer, db.ForeignKey("tenants.id"), nullable=False, index=True
    )

    order_id = db.Column(db.Integer, db.ForeignKey("sales_orders.id"), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False)
    description = db.Column(db.String(255))
    quantity = db.Column(db.Numeric(12, 2), nullable=False)
    unit_price = db.Column(db.Numeric(12, 2), nullable=False)
    discount_percent = db.Column(db.Float, default=0.0)
    tax_id = db.Column(db.Integer, nullable=True)
    uom_id = db.Column(db.Integer, nullable=True)
    total_price = db.Column(db.Numeric(12, 2), nullable=False)

    tenant = db.relationship("Tenant")
    order = db.relationship("SalesOrder", back_populates="lines")
    product = db.relationship("Product")
