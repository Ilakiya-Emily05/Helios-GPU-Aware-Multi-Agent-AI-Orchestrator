from fastapi import UploadFile
from app.agents.llm_agent import generate_response
from app.agents.vision_agent import process_image
from app.agents.risk_agent import analyze_risk
from app.scheduler.gpu_scheduler import GPUScheduler, ScheduledTask, Priority
from app.utils.metrics import now, elapsed_ms, estimate_throughput, gpu_metrics


async def run_pipeline(input_text: str, file: UploadFile | None = None):
    pipeline_start = now()

    file_bytes = None
    if file is not None:
        file_bytes = await file.read()

    scheduler = GPUScheduler()

    tasks = [
        ScheduledTask(
            name="vision_agent",
            func=process_image,
            args=[file_bytes],
            priority=Priority.HIGH,
        ),
        ScheduledTask(
            name="llm_agent",
            func=generate_response,
            args=[input_text],
            priority=Priority.MEDIUM,
        ),
    ]

    scheduled_output = await scheduler.execute(tasks)

    vision_result = scheduled_output["results"]["vision_agent"]
    llm_result = scheduled_output["results"]["llm_agent"]

    risk_start = now()
    risk_result = analyze_risk(vision_result, llm_result)
    risk_latency = elapsed_ms(risk_start)

    total_latency = elapsed_ms(pipeline_start)

    return {
        "system": "Helios GPU-Aware Multi-Agent AI Orchestrator",
        "status": "success",
        "input": {
            "text": input_text,
            "file_received": file is not None,
            "filename": file.filename if file else None,
        },
        "agents": {
            "vision": vision_result,
            "llm": llm_result,
            "risk": risk_result,
        },
        "scheduler": {
            "execution_mode": scheduled_output["execution_mode"],
            "scheduler_latency_ms": scheduled_output["total_scheduler_latency_ms"],
            "gpu_status": scheduled_output["gpu_status"],
        },
        "performance": {
            "total_pipeline_latency_ms": total_latency,
            "risk_agent_latency_ms": risk_latency,
            "estimated_agent_throughput_per_sec": estimate_throughput(3, total_latency),
            "gpu_metrics": gpu_metrics(),
        },
    }