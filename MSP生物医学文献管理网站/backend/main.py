# backend/main.py
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
from backend.routers import projects, literature

app = FastAPI(title="MSP 文献管理系统")

app.include_router(projects.router)
app.include_router(literature.router)

FRONTEND_DIR = Path(__file__).parent.parent / "frontend"

app.mount("/css", StaticFiles(directory=FRONTEND_DIR / "css"), name="css")
app.mount("/js",  StaticFiles(directory=FRONTEND_DIR / "js"),  name="js")

@app.get("/healthz")
def health():
    return {"status": "ok"}

@app.get("/{full_path:path}")
def serve_spa(full_path: str):
    return FileResponse(FRONTEND_DIR / "index.html")
