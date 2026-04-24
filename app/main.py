from fastapi import FastAPI
from app.api.routes import router
app = FastAPI(
    title="Helios GPU-Aware Multi-Agent AI Orchestrator",
    description="Parallel AI agent orchestration with scheduling, metrics, and GPU-aware execution design.",
    version="1.0.0",
)

app.include_router(router, prefix="/api/v1")


@app.get("/")
def root():
    return {
        "project": "Helios",
        "status": "running",
        "docs": "/docs",
    }