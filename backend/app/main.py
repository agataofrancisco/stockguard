"""Aplicação FastAPI do sistema de estoque StockGuard."""

from __future__ import annotations

from fastapi import FastAPI

from .products.router import router as products_router
from .orders.router import router as orders_router


def create_app() -> FastAPI:
    app = FastAPI(
        title="StockGuard",
        version="0.1.0",
        docs_url="/docs",
        redoc_url=None,
    )

    app.include_router(products_router)
    app.include_router(orders_router)

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app


app = create_app()
