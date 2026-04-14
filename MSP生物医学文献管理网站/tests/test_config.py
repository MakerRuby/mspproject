import os
from pathlib import Path


def test_data_dir_is_under_home():
    from backend.config import DATA_DIR
    assert DATA_DIR.is_relative_to(Path.home()) or str(DATA_DIR).startswith(str(Path.home()))


def test_subdirs_defined():
    from backend.config import PDFS_DIR, WIKI_DIR, DB_PATH
    assert str(PDFS_DIR).endswith("pdfs")
    assert str(WIKI_DIR).endswith("wiki")
    assert str(DB_PATH).endswith("msp.db")
