# backend/main.py
from fastapi import FastAPI
from backend.routers import projects, literature

app = FastAPI(title="MSP 文献管理系统")

app.include_router(projects.router)
app.include_router(literature.router)


@app.get("/healthz")
def health():
    return {"status": "ok"}
