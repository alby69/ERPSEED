"""
Sales Repository - SQLAlchemy implementation for Sales Orders.
"""
import logging
from typing import Optional, List, Dict, Any
from datetime import datetime, date

logger = logging.getLogger(__name__)


class SalesOrderRepository:
    """SQLAlchemy repository for SalesOrder entity."""

    def __init__(self, db=None):
        self.db = db

    def _get_order_class(self):
        from backend.modules.sales.infrastructure.models import SalesOrder
        return SalesOrder

    def _get_line_class(self):
        from backend.modules.sales.infrastructure.models import SalesOrderLine
        return SalesOrderLine

    def _get_soggetto_class(self):
        from backend.modules.entities.soggetto import Soggetto
        return Soggetto

    def _finish(self, commit: bool = True) -> None:
        if commit:
            self.db.session.commit()
        else:
            self.db.session.flush()

    def create(self, data: Dict[str, Any], commit: bool = True) -> Dict[str, Any]:
        SalesOrder = self._get_order_class()
        SalesOrderLine = self._get_line_class()

        order = SalesOrder()
        order.tenant_id = data.get("tenant_id", 0)
        order.number = data.get("number", "")
        if data.get("date"):
            if isinstance(data["date"], date):
                order.date = data["date"]
            elif isinstance(data["date"], str):
                order.date = datetime.strptime(data["date"][:10], "%Y-%m-%d").date()
        else:
            order.date = date.today()

        order.customer_id = data.get("customer_id", 0)
        order.pricelist_id = data.get("pricelist_id")
        order.currency_id = data.get("currency_id", "EUR") or "EUR"
        order.payment_term_id = data.get("payment_term_id")
        order.billing_address_id = data.get("billing_address_id")
        order.shipping_address_id = data.get("shipping_address_id")
        order.salesperson_id = data.get("salesperson_id")
        order.customer_reference = data.get("customer_reference", "")
        order.warehouse_id = data.get("warehouse_id")
        order.notes = data.get("notes", "")
        order.status = data.get("status", "draft")
        order.type = data.get("type", "order")

        if data.get("expiry_date"):
            if isinstance(data["expiry_date"], date):
                order.expiry_date = data["expiry_date"]
            elif isinstance(data["expiry_date"], str):
                order.expiry_date = datetime.strptime(data["expiry_date"][:10], "%Y-%m-%d").date()

        total = 0.0
        for line_data in data.get("lines", []):
            line = SalesOrderLine()
            line.tenant_id = order.tenant_id
            line.product_id = line_data.get("product_id", 0)
            line.description = line_data.get("description", "")
            line.quantity = float(line_data.get("quantity", 0))
            line.unit_price = float(line_data.get("unit_price", 0))
            line.discount_percent = float(line_data.get("discount_percent", 0))
            line.tax_id = line_data.get("tax_id")
            line.uom_id = line_data.get("uom_id")

            discount_factor = max(0.0, 1.0 - (line.discount_percent / 100.0))
            line.total_price = line.quantity * line.unit_price * discount_factor
            total += line.total_price
            order.lines.append(line)

        order.total_amount = total

        self.db.session.add(order)
        self._finish(commit)

        return self._to_dict(order)

    def find_by_id(self, order_id: int, tenant_id: int) -> Optional[Dict[str, Any]]:
        SalesOrder = self._get_order_class()
        order = SalesOrder.query.filter_by(id=order_id, tenant_id=tenant_id).first()
        if not order:
            return None
        return self._to_dict(order)

    def find_all(
        self,
        tenant_id: int,
        search: str = None,
        status: str = None,
        customer_id: int = None,
        order_type: str = None,
        page: int = 1,
        per_page: int = 20,
        sort_by: str = "date",
        sort_order: str = "desc"
    ) -> Dict[str, Any]:
        SalesOrder = self._get_order_class()

        query = SalesOrder.query.filter_by(tenant_id=tenant_id)

        if search:
            query = query.filter(SalesOrder.number.ilike(f"%{search}%"))

        if status:
            query = query.filter_by(status=status)

        if customer_id:
            query = query.filter_by(customer_id=customer_id)

        if order_type:
            query = query.filter_by(type=order_type)

        total = query.count()

        sort_column = getattr(SalesOrder, sort_by, SalesOrder.date)
        if sort_order == "desc":
            query = query.order_by(sort_column.desc())
        else:
            query = query.order_by(sort_column.asc())

        items = query.offset((page - 1) * per_page).limit(per_page).all()

        return {
            "items": [self._to_dict(o) for o in items],
            "total": total,
            "page": page,
            "per_page": per_page,
        }

    def update(self, order_id: int, tenant_id: int, changes: Dict[str, Any], commit: bool = True) -> Optional[Dict[str, Any]]:
        SalesOrder = self._get_order_class()

        order = SalesOrder.query.filter_by(id=order_id, tenant_id=tenant_id).first()
        if not order:
            return None

        old_data = self._to_dict(order)

        for key, value in changes.items():
            if key == "date" and value:
                value = datetime.strptime(value[:10], "%Y-%m-%d").date() if isinstance(value, str) else value
            if key == "expiry_date" and value:
                value = datetime.strptime(value[:10], "%Y-%m-%d").date() if isinstance(value, str) else value
            if hasattr(order, key) and key != "lines":
                setattr(order, key, value)

        self._finish(commit)

        new_data = self._to_dict(order)

        return {"old": old_data, "new": new_data}

    def delete(self, order_id: int, tenant_id: int, commit: bool = True) -> Optional[Dict[str, Any]]:
        SalesOrder = self._get_order_class()

        order = SalesOrder.query.filter_by(id=order_id, tenant_id=tenant_id).first()
        if not order:
            return None

        order_data = self._to_dict(order)

        self.db.session.delete(order)
        self._finish(commit)

        return order_data

    def confirm(self, order_id: int, tenant_id: int, commit: bool = True) -> Optional[Dict[str, Any]]:
        return self.update(order_id, tenant_id, {"status": "confirmed"}, commit=commit)

    def cancel(self, order_id: int, tenant_id: int, commit: bool = True) -> Optional[Dict[str, Any]]:
        return self.update(order_id, tenant_id, {"status": "cancelled"}, commit=commit)

    def check_can_delete(self, order_id: int, tenant_id: int) -> Dict[str, Any]:
        SalesOrder = self._get_order_class()
        order = SalesOrder.query.filter_by(id=order_id, tenant_id=tenant_id).first()

        if not order:
            return {"can_delete": False, "reason": "Order not found"}

        if order.status not in ["draft", "cancelled"]:
            return {"can_delete": False, "reason": f"Cannot delete order with status '{order.status}'"}

        return {"can_delete": True}

    def _to_dict(self, order) -> Dict[str, Any]:
        return {
            "id": order.id,
            "tenant_id": order.tenant_id,
            "number": order.number,
            "date": order.date.isoformat() if order.date else None,
            "customer_id": order.customer_id,
            "pricelist_id": getattr(order, 'pricelist_id', None),
            "currency_id": getattr(order, 'currency_id', 'EUR') or 'EUR',
            "payment_term_id": getattr(order, 'payment_term_id', None),
            "billing_address_id": getattr(order, 'billing_address_id', None),
            "shipping_address_id": getattr(order, 'shipping_address_id', None),
            "salesperson_id": getattr(order, 'salesperson_id', None),
            "customer_reference": getattr(order, 'customer_reference', ''),
            "warehouse_id": getattr(order, 'warehouse_id', None),
            "status": order.status,
            "type": getattr(order, 'type', "order"),
            "expiry_date": order.expiry_date.isoformat() if getattr(order, 'expiry_date', None) else None,
            "total_amount": order.total_amount,
            "notes": order.notes,
            "lines": [
                {
                    "id": line.id,
                    "product_id": line.product_id,
                    "description": line.description,
                    "quantity": line.quantity,
                    "unit_price": line.unit_price,
                    "discount_percent": getattr(line, 'discount_percent', 0.0),
                    "tax_id": getattr(line, 'tax_id', None),
                    "uom_id": getattr(line, 'uom_id', None),
                    "total_price": line.total_price,
                }
                for line in order.lines
            ],
            "created_at": order.created_at.isoformat() if order.created_at else None,
            "updated_at": order.updated_at.isoformat() if order.updated_at else None,
        }
