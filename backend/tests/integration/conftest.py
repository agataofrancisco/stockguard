"""Fixtures de integração contra PostgreSQL real.

Requer DATABASE_URL a apontar para um PostgreSQL (fornecido pelo CI via
postgres:16 ou localmente via docker). Os testes são ignorados quando não há
base de dados disponível.
"""

from __future__ import annotations

import os

import pytest
from sqlalchemy import create_engine, text

DATABASE_URL = os.getenv("DATABASE_URL")
TEST_DB = "stockguard_test"


def _postgres_available() -> bool:
    if not DATABASE_URL:
        return False
    try:
        engine = create_engine(DATABASE_URL, pool_pre_ping=True)
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception:
        return False


pytestmark = pytest.mark.integration


@pytest.fixture(scope="session", autouse=True)
def require_postgres():
    if not _postgres_available():
        pytest.skip("PostgreSQL não disponível (defina DATABASE_URL)")


@pytest.fixture(scope="session")
def test_database_url():
    """URL da base de dados de testes (cria a base de dados se necessário)."""
    base_url = DATABASE_URL.rsplit("/", 1)[0]
    db_url = f"{base_url}/{TEST_DB}"
    # A URL sem nome da base tenta ligar a uma base com o nome do utilizador,
    # que não existe necessariamente no PostgreSQL do CI.
    engine = create_engine(DATABASE_URL, isolation_level="AUTOCOMMIT")
    with engine.connect() as conn:
        conn.execute(text(f'DROP DATABASE IF EXISTS "{TEST_DB}"'))
        conn.execute(text(f'CREATE DATABASE "{TEST_DB}"'))
    engine.dispose()
    # O env.py do Alembic lê DATABASE_URL diretamente e substituiria a URL
    # configurada abaixo; apontá-lo à base isolada criada para os testes.
    os.environ["DATABASE_URL"] = db_url
    return db_url


@pytest.fixture
def db_session(test_database_url):
    """Sessão SQLAlchemy com migrations aplicadas e transação rollback após o teste."""
    from alembic import command
    from alembic.config import Config

    alembic_cfg = Config("alembic.ini")
    alembic_cfg.set_main_option("sqlalchemy.url", test_database_url)
    command.upgrade(alembic_cfg, "head")

    from app.db.session import dispose_engine, get_engine, get_session_factory

    get_engine(test_database_url)
    factory = get_session_factory(test_database_url)
    session = factory()
    try:
        yield session
    finally:
        session.rollback()
        session.close()
        dispose_engine()
