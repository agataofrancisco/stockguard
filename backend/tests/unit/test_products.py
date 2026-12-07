"""Testes de unidade para o serviço de produtos (sem banco de dados real)."""

from app.products.service import create_product, get_product_by_sku, update_product


def _produto_in(sku="TEST-001", name="Teste", price=10.0, stock=5, description=None):
    class P:
        def model_dump(self):
            return {
                "sku": sku,
                "name": name,
                "price": price,
                "stock": stock,
                "description": description,
            }

    return P()


def test_criar_produto():
    from app.db.base import Base
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session = Session(engine)

    produto = create_product(session, _produto_in())
    assert produto.id is not None
    assert produto.sku == "TEST-001"
    assert produto.stock == 5
    assert get_product_by_sku(session, "TEST-001") is not None


def test_atualizar_produto():
    from app.db.base import Base
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session = Session(engine)

    produto = create_product(session, _produto_in())
    atualizado = update_product(
        session,
        produto,
        type("U", (), {"model_dump": lambda self, exclude_unset=False: {"stock": 10}})(),
    )
    assert atualizado.stock == 10
