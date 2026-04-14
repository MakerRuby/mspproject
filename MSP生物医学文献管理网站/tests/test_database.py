import sqlite3
import pytest
from pathlib import Path


def test_create_tables_creates_projects_table(tmp_path):
    from backend.database import create_tables
    db_path = tmp_path / "test.db"
    conn = sqlite3.connect(db_path)
    create_tables(conn)
    cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = {row[0] for row in cursor.fetchall()}
    assert "projects" in tables
    assert "literature" in tables
    assert "annotations" in tables
    conn.close()


def test_projects_table_has_required_columns(tmp_path):
    from backend.database import create_tables
    db_path = tmp_path / "test.db"
    conn = sqlite3.connect(db_path)
    create_tables(conn)
    cursor = conn.execute("PRAGMA table_info(projects)")
    columns = {row[1] for row in cursor.fetchall()}
    assert {"id", "name", "description", "created_at", "updated_at"}.issubset(columns)
    conn.close()


def test_literature_table_has_required_columns(tmp_path):
    from backend.database import create_tables
    db_path = tmp_path / "test.db"
    conn = sqlite3.connect(db_path)
    create_tables(conn)
    cursor = conn.execute("PRAGMA table_info(literature)")
    columns = {row[1] for row in cursor.fetchall()}
    required = {"id", "project_id", "title", "authors", "journal", "year",
                "doi", "pmid", "pdf_path", "wiki_path", "wiki_status", "created_at"}
    assert required.issubset(columns)
    conn.close()
