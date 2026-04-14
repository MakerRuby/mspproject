# backend/routers/literature.py
import sqlite3
from fastapi import APIRouter, HTTPException, Depends
from backend.models import LiteratureCreate, LiteratureUpdate, LiteratureResponse
import backend.database as db_module

router = APIRouter(prefix="/api/literature", tags=["literature"])


def get_db():
    conn = db_module.init_db(db_module.DB_PATH)
    try:
        yield conn
    finally:
        conn.close()


@router.post("", status_code=201, response_model=LiteratureResponse)
def create_literature(body: LiteratureCreate, conn=Depends(get_db)):
    if body.doi:
        existing = conn.execute(
            "SELECT id FROM literature WHERE doi = ?", (body.doi,)
        ).fetchone()
        if existing:
            raise HTTPException(status_code=409, detail="DOI already exists")
    try:
        cur = conn.execute(
            """INSERT INTO literature
               (project_id, title, authors, journal, year, doi, pmid, abstract)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?) RETURNING *""",
            (body.project_id, body.title, body.authors, body.journal,
             body.year, body.doi, body.pmid, body.abstract),
        )
        row = cur.fetchone()
        conn.commit()
        # 更新 FTS 索引
        conn.execute(
            "INSERT INTO literature_fts(rowid, title, abstract, authors) VALUES (?, ?, ?, ?)",
            (row["id"], row["title"], row["abstract"], row["authors"]),
        )
        conn.commit()
        return dict(row)
    except sqlite3.IntegrityError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.get("/search", response_model=list[LiteratureResponse])
def search_literature(q: str, project_id: int, conn=Depends(get_db)):
    rows = conn.execute(
        """SELECT l.* FROM literature l
           JOIN literature_fts f ON l.id = f.rowid
           WHERE f.literature_fts MATCH ? AND l.project_id = ?
           ORDER BY rank""",
        (q, project_id),
    ).fetchall()
    return [dict(r) for r in rows]


@router.get("", response_model=list[LiteratureResponse])
def list_literature(project_id: int, conn=Depends(get_db)):
    rows = conn.execute(
        "SELECT * FROM literature WHERE project_id = ? ORDER BY created_at DESC",
        (project_id,),
    ).fetchall()
    return [dict(r) for r in rows]


@router.get("/{lit_id}", response_model=LiteratureResponse)
def get_literature(lit_id: int, conn=Depends(get_db)):
    row = conn.execute("SELECT * FROM literature WHERE id = ?", (lit_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Literature not found")
    return dict(row)


@router.patch("/{lit_id}", response_model=LiteratureResponse)
def update_literature(lit_id: int, body: LiteratureUpdate, conn=Depends(get_db)):
    row = conn.execute("SELECT * FROM literature WHERE id = ?", (lit_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Literature not found")
    updates = {k: v for k, v in body.model_dump().items() if v is not None}
    if updates:
        set_clause = ", ".join(f"{k} = ?" for k in updates)
        conn.execute(
            f"UPDATE literature SET {set_clause} WHERE id = ?",
            (*updates.values(), lit_id),
        )
        conn.commit()
    return dict(conn.execute("SELECT * FROM literature WHERE id = ?", (lit_id,)).fetchone())


@router.delete("/{lit_id}", status_code=204)
def delete_literature(lit_id: int, conn=Depends(get_db)):
    row = conn.execute("SELECT id FROM literature WHERE id = ?", (lit_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Literature not found")
    conn.execute("DELETE FROM literature WHERE id = ?", (lit_id,))
    conn.commit()
