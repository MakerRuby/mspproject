# backend/models.py
from typing import Optional, Literal
from pydantic import BaseModel


# ── 课题 ──────────────────────────────────────────────
class ProjectCreate(BaseModel):
    name: str
    description: str = ""


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None


class ProjectResponse(BaseModel):
    id: int
    name: str
    description: str
    created_at: str
    updated_at: str
    literature_count: int = 0


# ── 文献 ──────────────────────────────────────────────
WikiStatus = Literal["pending", "compiling", "done", "error"]


class LiteratureCreate(BaseModel):
    project_id: int
    title: str
    authors: str = ""
    journal: str = ""
    year: Optional[int] = None
    doi: Optional[str] = None
    pmid: Optional[str] = None
    abstract: str = ""
    wiki_status: WikiStatus = "pending"


class LiteratureUpdate(BaseModel):
    title: Optional[str] = None
    authors: Optional[str] = None
    journal: Optional[str] = None
    year: Optional[int] = None
    abstract: Optional[str] = None
    wiki_status: Optional[WikiStatus] = None


class LiteratureResponse(BaseModel):
    id: int
    project_id: int
    title: str
    authors: str
    journal: str
    year: Optional[int]
    doi: Optional[str]
    pmid: Optional[str]
    abstract: str
    pdf_path: Optional[str]
    wiki_path: Optional[str]
    wiki_status: WikiStatus
    created_at: str
