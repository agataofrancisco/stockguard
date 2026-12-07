"""Testes de integração contra PostgreSQL real para compras atômicas."""

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from app.db.session import dispose_engine, get_engine
from app.main import create_app
from fastapi.testclient import TestClient


def _override_db(db_url):
    dispose_engine()
    get_engine(db_url)


def test_criar_produto_e_comprar_ultimo_item(test_database_url, db_session):
    _override_db(test_database_url)
    app = create_app()
    client = TestClient(app)

    # Criar produto com stock 1
    resp = client.post(
        "/products",
        json={
            "sku": "LAST-001",
            "name": "Último Item",
            "price": 99.99,
            "stock": 1,
        },
    )
    assert resp.status_code == 201, resp.text
    produto_id = resp.json()["id"]

    # Primeira compra tem sucesso
    r1 = client.post("/orders", json={"product_id": produto_id, "quantity": 1})
    assert r1.status_code == 201, r1.text
    assert r1.json()["remaining_stock"] == 0

    # Segunda compra falha (stock esgotado)
    r2 = client.post("/orders", json={"product_id": produto_id, "quantity": 1})
    assert r2.status_code == 409, r2.text


def test_duas_compras_simultaneas_do_ultimo_item(test_database_url, db_session):
    """Duas transações independentes disputam a mesma unidade em PostgreSQL."""
    _override_db(test_database_url)
    app = create_app()
    client = TestClient(app)
    created = client.post(
        "/products",
        json={"sku": "RACE-001", "name": "Última unidade", "price": 99.99, "stock": 1},
    )
    assert created.status_code == 201, created.text
    product_id = created.json()["id"]
    ready = Barrier(3, timeout=10)

    def buy() -> int:
        with TestClient(app) as worker_client:
            ready.wait()
            response = worker_client.post("/orders", json={"product_id": product_id, "quantity": 1})
            return response.status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        first = pool.submit(buy)
        second = pool.submit(buy)
        ready.wait()
        statuses = sorted((first.result(timeout=15), second.result(timeout=15)))

    assert statuses == [201, 409]
    product = client.get(f"/products/{product_id}")
    assert product.status_code == 200
    assert product.json()["stock"] == 0


def test_sku_duplicado_devolve_409(test_database_url, db_session):
    _override_db(test_database_url)
    app = create_app()
    client = TestClient(app)

    client.post(
        "/products",
        json={
            "sku": "DUP-001",
            "name": "Produto A",
            "price": 10.0,
            "stock": 5,
        },
    )
    r = client.post(
        "/products",
        json={
            "sku": "DUP-001",
            "name": "Produto B",
            "price": 20.0,
            "stock": 3,
        },
    )
    assert r.status_code == 409, r.text


def test_produto_inexistente_devolve_404(test_database_url, db_session):
    _override_db(test_database_url)
    app = create_app()
    client = TestClient(app)

    r = client.get("/products/99999")
    assert r.status_code == 404, r.text
