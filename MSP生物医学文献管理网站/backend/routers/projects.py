# backend/routers/projects.py
import sqlite3
from fastapi import APIRouter, HTTPException, Depends
from backend.models import ProjectCreate, ProjectUpdate, ProjectResponse
from backend.database import init_db

router = APIRouter(prefix="/api/projects", tags=["projects"])


def get_db():
    import backend.database as db_module
    conn = init_db(db_module.DB_PATH)
    try:
        yield conn
    finally:
        conn.close()


def _row_to_project(row: sqlite3.Row, conn: sqlite3.Connection) -> dict:
    d = dict(row)
    count = conn.execute(
        "SELECT COUNT(*) FROM literature WHERE project_id = ?", (d["id"],)
    ).fetchone()[0]
    d["literature_count"] = count
    return d


@router.post("", status_code=201, response_model=ProjectResponse)
def create_project(body: ProjectCreate, conn=Depends(get_db)):
    cur = conn.execute(
        "INSERT INTO projects (name, description) VALUES (?, ?) RETURNING *",
        (body.name, body.description),
    )
    row = cur.fetchone()
    conn.commit()
    return _row_to_project(row, conn)


@router.get("", response_model=list[ProjectResponse])
def list_projects(conn=Depends(get_db)):
    rows = conn.execute("SELECT * FROM projects ORDER BY created_at DESC").fetchall()
    return [_row_to_project(r, conn) for r in rows]


@router.get("/{project_id}", response_model=ProjectResponse)
def get_project(project_id: int, conn=Depends(get_db)):
    row = conn.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Project not found")
    return _row_to_project(row, conn)


@router.patch("/{project_id}", response_model=ProjectResponse)
def update_project(project_id: int, body: ProjectUpdate, conn=Depends(get_db)):
    row = conn.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Project not found")
    updates = {k: v for k, v in body.model_dump().items() if v is not None}
    if updates:
        set_clause = ", ".join(f"{k} = ?" for k in updates)
        set_clause += ", updated_at = datetime('now')"
        conn.execute(
            f"UPDATE projects SET {set_clause} WHERE id = ?",
            (*updates.values(), project_id),
        )
        conn.commit()
    return _row_to_project(
        conn.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone(),
        conn,
    )


@router.delete("/{project_id}", status_code=204)
def delete_project(project_id: int, conn=Depends(get_db)):
    row = conn.execute("SELECT id FROM projects WHERE id = ?", (project_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Project not found")
    conn.execute("DELETE FROM projects WHERE id = ?", (project_id,))
    conn.commit()
