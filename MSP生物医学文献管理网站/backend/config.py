# backend/config.py
from pathlib import Path

# 所有用户数据存于 ~/msp-lit/，与程序目录完全分离
DATA_DIR = Path.home() / "msp-lit"
PDFS_DIR = DATA_DIR / "pdfs"
WIKI_DIR = DATA_DIR / "wiki"
DB_PATH = DATA_DIR / "msp.db"
CONFIG_PATH = DATA_DIR / "config.json"


def ensure_dirs() -> None:
    """应用启动时调用，确保所有数据目录存在。"""
    for d in (DATA_DIR, PDFS_DIR, WIKI_DIR):
        d.mkdir(parents=True, exist_ok=True)
