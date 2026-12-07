"""Serviço de pedidos com transação atômica.

O ponto crítico: a compra decrementa o stock APENAS se houver unidade disponível,
dentro de uma única transação com bloqueio SELECT ... FOR UPDATE. Isso evita
venda duplicada do mesmo item (overselling) quando duas compras chegam ao
mesmo tempo.
"""

from __future__ import annotations

from decimal import Decimal

from sqlalchemy.orm import Session

from ..db.models import Order, OrderStatus, Product


class InsufficientStockError(Exception):
    """Stock insuficiente para completar a compra."""


def purchase(session: Session, product_id: int, quantity: int) -> Order:
    """Compra atômica: bloqueia o produto, verifica stock, decrementa e cria o pedido.

    Levanta InsufficientStockError se não houver stock suficiente.
    """
    # Bloqueia a linha do produto para esta transação. Outras transações que
    # tentarem comprar o mesmo produto esperarão ou receberão erro de lock,
    # garantindo que apenas uma decremente o stock até esgotar.
    product = (
        session.query(Product)
        .filter(Product.id == product_id)
        .with_for_update()
        .first()
    )

    if product is None:
        raise InsufficientStockError("product_not_found")

    if product.stock < quantity:
        raise InsufficientStockError("insufficient_stock")

    # Decrementa o stock dentro da mesma transação
    product.stock -= quantity

    order = Order(
        product_id=product_id,
        quantity=quantity,
        unit_price=product.price,
        total_price=product.price * quantity,
        status=OrderStatus.completed,
    )
    session.add(order)
    session.flush()

    return order


def get_order(session: Session, order_id: int) -> Order | None:
    return session.get(Order, order_id)


def list_orders(session: Session):
    return session.query(Order).order_by(Order.created_at.desc()).all()
