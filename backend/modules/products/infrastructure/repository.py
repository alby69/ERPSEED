# mypy: disable-error-code="name-defined,assignment"
"""
Product Repository - SQLAlchemy implementation for Products.

This is the infrastructure layer that handles persistence.
"""
import logging
from datetime import datetime
from typing import Any

logger = logging.getLogger(__name__)


class ProductRepository:
    """SQLAlchemy repository for Product entity."""

    def __init__(self, db=None):
        self.db = db

    def _get_model_class(self):
        """Get the Product model class lazily."""
        from backend.modules.products.infrastructure.models import Product
        return Product

    def _finish(self, commit: bool = True) -> None:
        if commit:
            self.db.session.commit()
        else:
            self.db.session.flush()

    def create(self, data: dict[str, Any], commit: bool = True) -> dict[str, Any]:
        """Create a new product."""
        Product = self._get_model_class()

        product = Product()
        for key, value in data.items():
            if hasattr(product, key):
                if key in ("created_at", "updated_at", "deleted_at") and isinstance(value, str):
                    try:
                        value = datetime.fromisoformat(value)
                    except ValueError:
                        value = None
                setattr(product, key, value)

        self.db.session.add(product)
        self._finish(commit)

        return self._to_dict(product)

    def find_by_id(self, product_id: int, tenant_id: int) -> dict[str, Any] | None:
        """Find a product by ID."""
        Product = self._get_model_class()

        product = Product.query.filter_by(id=product_id, tenant_id=tenant_id).first()
        if not product:
            return None

        return self._to_dict(product)

    def find_by_code(self, code: str, tenant_id: int) -> dict[str, Any] | None:
        """Find a product by code."""
        Product = self._get_model_class()

        product = Product.query.filter_by(code=code, tenant_id=tenant_id).first()
        if not product:
            return None

        return self._to_dict(product)

    def find_all(
        self,
        tenant_id: int,
        search: str = None,
        category: str = None,
        is_active: bool = None,
        min_price: float = None,
        max_price: float = None,
        page: int = 1,
        per_page: int = 20,
        sort_by: str = "name",
        sort_order: str = "asc"
    ) -> dict[str, Any]:
        """Find products with filtering and pagination."""
        Product = self._get_model_class()

        query = Product.query.filter_by(tenant_id=tenant_id)

        if search:
            search_term = f"%{search}%"
            query = query.filter(
                (Product.name.ilike(search_term)) |
                (Product.code.ilike(search_term)) |
                (Product.description.ilike(search_term))
            )

        if category:
            query = query.filter_by(category=category)

        if is_active is not None:
            query = query.filter_by(is_active=is_active)

        if min_price is not None:
            query = query.filter(Product.unit_price >= min_price)

        if max_price is not None:
            query = query.filter(Product.unit_price <= max_price)

        total = query.count()

        if sort_by:
            sort_column = getattr(Product, sort_by, Product.name)
            if sort_order == "desc":
                query = query.order_by(sort_column.desc())
            else:
                query = query.order_by(sort_column.asc())

        items = query.offset((page - 1) * per_page).limit(per_page).all()

        return {
            "items": [self._to_dict(p) for p in items],
            "total": total,
            "page": page,
            "per_page": per_page,
        }

    def update(self, product_id: int, tenant_id: int, changes: dict[str, Any], commit: bool = True) -> dict[str, Any] | None:
        """Update a product."""
        Product = self._get_model_class()

        product = Product.query.filter_by(id=product_id, tenant_id=tenant_id).first()
        if not product:
            return None

        old_data = self._to_dict(product)

        for key, value in changes.items():
            if hasattr(product, key):
                if key in ("created_at", "updated_at", "deleted_at") and isinstance(value, str):
                    try:
                        value = datetime.fromisoformat(value)
                    except ValueError:
                        value = None
                setattr(product, key, value)

        self._finish(commit)

        new_data = self._to_dict(product)

        return {
            "old": old_data,
            "new": new_data,
        }

    def delete(self, product_id: int, tenant_id: int, commit: bool = True) -> dict[str, Any] | None:
        """Delete a product."""
        Product = self._get_model_class()

        product = Product.query.filter_by(id=product_id, tenant_id=tenant_id).first()
        if not product:
            return None

        product_data = self._to_dict(product)

        self.db.session.delete(product)
        self._finish(commit)

        return product_data

    def check_dependencies(self, product_id: int, tenant_id: int) -> dict[str, Any]:
        """Check if product has dependencies (orders, stock)."""
        from backend.modules.products.infrastructure.models import ProductStockModel
        from backend.modules.purchases.infrastructure.models import PurchaseOrderLine
        from backend.modules.sales.infrastructure.models import SalesOrderLine

        Product = self._get_model_class()
        product = Product.query.filter_by(id=product_id, tenant_id=tenant_id).first()

        if not product:
            return {"has_dependencies": False}

        sales_lines = SalesOrderLine.query.filter_by(product_id=product_id).count()
        purchase_lines = PurchaseOrderLine.query.filter_by(product_id=product_id).count()

        has_stock = (
            ProductStockModel.query.filter_by(product_id=product_id).first()
            is not None
        )

        return {
            "has_dependencies": sales_lines > 0 or purchase_lines > 0 or has_stock,
            "sales_order_lines": sales_lines,
            "purchase_order_lines": purchase_lines,
            "has_stock_records": has_stock,
        }

    def _to_dict(self, product) -> dict[str, Any]:
        """Convert model to dictionary."""
        return {
            "id": product.id,
            "tenant_id": product.tenant_id,
            "name": product.name,
            "code": product.code,
            "description": product.description,
            "unit_price": product.unit_price,
            "category": product.category,
            "sku": product.sku,
            "barcode": product.barcode,
            "is_active": product.is_active,
            "track_inventory": product.track_inventory,
            "current_stock": product.current_stock,
            "reorder_level": product.reorder_level,
            "unit_of_measure": product.unit_of_measure,
            "weight": product.weight,
            "dimensions": product.dimensions,
            "created_at": product.created_at.isoformat() if product.created_at else None,
            "updated_at": product.updated_at.isoformat() if product.updated_at else None,
        }
