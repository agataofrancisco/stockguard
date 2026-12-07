"""Router de produtos (CRUD simples)."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from ..db.session import session_scope
from ..db.models import Product
from .schemas import ProductCreate, ProductOut, ProductUpdate
from .service import create_product, get_product, get_product_by_sku, list_products, update_product

router = APIRouter(prefix="/products", tags=["products"])


@router.get("", response_model=list[ProductOut])
def list_products_endpoint():
    with session_scope() as session:
        return list_products(session)


@router.post("", response_model=ProductOut, status_code=status.HTTP_201_CREATED)
def create_product_endpoint(product_in: ProductCreate):
    with session_scope() as session:
        if get_product_by_sku(session, product_in.sku):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="sku_already_exists")
        return create_product(session, product_in)


@router.get("/{product_id}", response_model=ProductOut)
def get_product_endpoint(product_id: int):
    with session_scope() as session:
        product = get_product(session, product_id)
        if not product:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="product_not_found")
        return product


@router.patch("/{product_id}", response_model=ProductOut)
def update_product_endpoint(product_id: int, product_in: ProductUpdate):
    with session_scope() as session:
        product = get_product(session, product_id)
        if not product:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="product_not_found")
        return update_product(session, product, product_in)
