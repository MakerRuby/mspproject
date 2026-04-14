# tests/conftest.py
import pytest
import sqlite3
from pathlib import Path


@pytest.fixture
def db(tmp_path) -> sqlite3.Connection:
    """每个测试用独立的数据库。"""
    from backend.database import create_tables
    conn = sqlite3.connect(tmp_path / "test.db")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    create_tables(conn)
    yield conn
    conn.close()


@pytest.fixture
def client(tmp_path, monkeypatch):
    """FastAPI 测试客户端，注入测试数据库。"""
    import backend.database as db_module
    # monkeypatch 必须在 TestClient 初始化（触发 get_db）前设置
    monkeypatch.setattr(db_module, "DB_PATH", tmp_path / "test.db")
    # 预先初始化测试数据库（建表）
    from backend.database import init_db
    conn = init_db(tmp_path / "test.db")
    conn.close()
    from backend import main
    from fastapi.testclient import TestClient
    with TestClient(main.app) as c:
        yield c
