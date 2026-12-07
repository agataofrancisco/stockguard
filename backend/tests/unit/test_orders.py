"""Testes de unidade para compra atômica (sem banco de dados real)."""

from app.db.models import OrderStatus, Product
from app.orders.service import InsufficientStockError, purchase


def test_compra_decrementa_stock():
    from app.db.base import Base
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session = Session(engine)

    produto = Product(sku="ATOM-001", name="Atom", price=10.0, stock=5)
    session.add(produto)
    session.flush()

    ordem = purchase(session, produto.id, 2)
    assert ordem.status == OrderStatus.completed
    assert ordem.quantity == 2
    assert produto.stock == 3  # 5 - 2


def test_compra_stock_insuficiente_levanta_erro():
    from app.db.base import Base
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session = Session(engine)

    produto = Product(sku="ATOM-002", name="Atom2", price=10.0, stock=1)
    session.add(produto)
    session.flush()

    try:
        purchase(session, produto.id, 5)
        raise AssertionError("Deveria levantar InsufficientStockError")
    except InsufficientStockError:
        assert produto.stock == 1  # não alterado
