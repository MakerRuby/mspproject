# backend/main.py
from fastapi import FastAPI
from backend.routers import projects

app = FastAPI(title="MSP 文献管理系统")

app.include_router(projects.router)

# literature router 在 Task 6 添加


@app.get("/healthz")
def health():
    return {"status": "ok"}
