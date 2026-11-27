"""Fixture bersama untuk tes (pemilik: Gibran)."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture(scope="session")
def app():
    from app import create_app
    a = create_app()
    a.config.update(TESTING=True)
    return a


@pytest.fixture()
def client(app):
    return app.test_client()
