"""Script de seed: cria produtos com stock inicial. Idempotente."""

from __future__ import annotations

from app.db.session import session_scope
from app.db.models import Product


def run() -> None:
    produtos = [
        ("IPHONE-15-128", "iPhone 15 128GB", "Smartphone Apple", 999.00, 1),
        ("GALAXY-S24", "Samsung Galaxy S24", "Smartphone Samsung", 899.00, 5),
        ("IPAD-AIR", "iPad Air M2", "Tablet Apple", 699.00, 3),
        ("MACBOOK-AIR", "MacBook Air M2", "Laptop Apple", 1299.00, 2),
        ("SONY-WH-1000XM5", "Fone Sony WH-1000XM5", "Fone de ouvido", 399.00, 10),
    ]
    with session_scope() as session:
        for sku, name, desc, price, stock in produtos:
            exists = session.query(Product).filter(Product.sku == sku).first()
            if not exists:
                session.add(Product(sku=sku, name=name, description=desc, price=price, stock=stock))
    print("Seed concluído (idempotente).")


if __name__ == "__main__":
    run()
