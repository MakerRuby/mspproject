# tests/conftest.py
import pytest
import sqlite3
from pathlib import Path


@pytest.fixture
def db(tmp_path) -> sqlite3.Connection:
    """每个测试用独立的内存数据库。"""
    from backend.database import create_tables
    conn = sqlite3.connect(tmp_path / "test.db")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    create_tables(conn)
    yield conn
    conn.close()


@pytest.fixture
def client(db, monkeypatch, tmp_path):
    """FastAPI 测试客户端，注入测试数据库。"""
    from backend import main
    monkeypatch.setattr("backend.database.DB_PATH", tmp_path / "test.db")
    from fastapi.testclient import TestClient
    with TestClient(main.app) as c:
        yield c
