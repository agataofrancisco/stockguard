"""Serviço de produtos."""

from __future__ import annotations

from sqlalchemy.orm import Session

from ..db.models import Product


def get_product(session: Session, product_id: int) -> Product | None:
    return session.get(Product, product_id)


def get_product_by_sku(session: Session, sku: str) -> Product | None:
    return session.query(Product).filter(Product.sku == sku).first()


def list_products(session: Session):
    return session.query(Product).order_by(Product.created_at.desc()).all()


def create_product(session: Session, product_in) -> Product:
    product = Product(**product_in.model_dump())
    session.add(product)
    session.flush()
    return product


def update_product(session: Session, product: Product, product_in) -> Product:
    data = product_in.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(product, key, value)
    session.flush()
    return product
