# backend/database.py
import sqlite3
from pathlib import Path
from backend.config import DB_PATH, ensure_dirs


def get_connection(db_path: Path = DB_PATH) -> sqlite3.Connection:
    """返回启用 WAL 模式和外键约束的 SQLite 连接。"""
    ensure_dirs()
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def create_tables(conn: sqlite3.Connection) -> None:
    """创建所有表（幂等，已存在则跳过）。"""
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS projects (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT '',
            created_at  TEXT NOT NULL DEFAULT (datetime('now')),
            updated_at  TEXT NOT NULL DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS literature (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id   INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
            title        TEXT NOT NULL,
            authors      TEXT NOT NULL DEFAULT '',
            journal      TEXT NOT NULL DEFAULT '',
            year         INTEGER,
            doi          TEXT UNIQUE,
            pmid         TEXT UNIQUE,
            abstract     TEXT NOT NULL DEFAULT '',
            pdf_path     TEXT,
            wiki_path    TEXT,
            wiki_status  TEXT NOT NULL DEFAULT 'pending'
                         CHECK(wiki_status IN ('pending','compiling','done','error')),
            created_at   TEXT NOT NULL DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS annotations (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            literature_id INTEGER NOT NULL REFERENCES literature(id) ON DELETE CASCADE,
            page         INTEGER NOT NULL,
            x1 REAL, y1 REAL, x2 REAL, y2 REAL,
            color        TEXT NOT NULL DEFAULT 'yellow',
            note         TEXT NOT NULL DEFAULT '',
            created_at   TEXT NOT NULL DEFAULT (datetime('now'))
        );

        CREATE VIRTUAL TABLE IF NOT EXISTS literature_fts
            USING fts5(title, abstract, authors, content='literature', content_rowid='id');
    """)
    conn.commit()


def init_db(db_path: Path = DB_PATH) -> sqlite3.Connection:
    """获取连接并确保表已创建，返回连接供使用。"""
    conn = get_connection(db_path)
    create_tables(conn)
    return conn
