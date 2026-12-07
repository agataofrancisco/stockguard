import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


@pytest.fixture(autouse=True)
def demo_mode(monkeypatch):
    monkeypatch.setenv("DEMO_MODE", "true")
    if "DATABASE_URL" not in os.environ:
        monkeypatch.setenv(
            "DATABASE_URL", "postgresql+psycopg://stockguard:stockguard@localhost:5432/stockguard"
        )
