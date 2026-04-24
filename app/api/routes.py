from fastapi import APIRouter, UploadFile, File, Form
from app.services.orchestrator import run_pipeline

router = APIRouter()


@router.post("/analyze")
async def analyze(
    input_text: str = Form(...),
    file: UploadFile | None = File(None),
):
    return await run_pipeline(input_text=input_text, file=file)


@router.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "helios-orchestrator",
    }