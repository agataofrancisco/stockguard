"""Router de pedidos. A compra é atômica e evita overselling."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from ..db.session import session_scope
from .schemas import OrderCreate, OrderOut, PurchaseResult
from .service import InsufficientStockError, get_order, list_orders, purchase

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post("", response_model=PurchaseResult, status_code=status.HTTP_201_CREATED)
def create_order(order_in: OrderCreate):
    """Compra atômica.

    Se duas requisições chegarem ao mesmo tempo para o último item,
    apenas uma terá sucesso; a outra receberá 409.
    """
    with session_scope() as session:
        try:
            order = purchase(session, order_in.product_id, order_in.quantity)
        except InsufficientStockError as exc:
            detail = (
                "product_not_found" if str(exc) == "product_not_found" else "insufficient_stock"
            )
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=detail,
            ) from None
        session.refresh(order.product)
        return PurchaseResult(
            order_id=order.id,
            product_id=order.product_id,
            quantity=order.quantity,
            remaining_stock=order.product.stock,
            status=order.status.value,
        )


@router.get("", response_model=list[OrderOut])
def list_orders_endpoint():
    with session_scope() as session:
        return list_orders(session)


@router.get("/{order_id}", response_model=OrderOut)
def get_order_endpoint(order_id: int):
    with session_scope() as session:
        order = get_order(session, order_id)
        if not order:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="order_not_found")
        return order
