import asyncio
import time
import torch
from enum import Enum


class Priority(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class ScheduledTask:
    def __init__(self, name, func, args=None, priority=Priority.MEDIUM):
        self.name = name
        self.func = func
        self.args = args or []
        self.priority = priority


class GPUScheduler:
    def __init__(self):
        self.priority_order = {
            Priority.HIGH: 0,
            Priority.MEDIUM: 1,
            Priority.LOW: 2,
        }

    def get_gpu_status(self):
        if not torch.cuda.is_available():
            return {
                "gpu_available": False,
                "device": "cpu",
                "gpu_name": None,
                "allocated_memory_mb": 0,
                "reserved_memory_mb": 0,
            }

        return {
            "gpu_available": True,
            "device": "cuda",
            "gpu_name": torch.cuda.get_device_name(0),
            "allocated_memory_mb": round(torch.cuda.memory_allocated(0) / 1024**2, 2),
            "reserved_memory_mb": round(torch.cuda.memory_reserved(0) / 1024**2, 2),
        }

    async def execute(self, tasks: list[ScheduledTask]):
        sorted_tasks = sorted(
            tasks,
            key=lambda task: self.priority_order[task.priority],
        )

        loop = asyncio.get_event_loop()
        results = {}

        start = time.perf_counter()

        async_tasks = [
            loop.run_in_executor(None, task.func, *task.args)
            for task in sorted_tasks
        ]

        outputs = await asyncio.gather(*async_tasks)

        total_time = (time.perf_counter() - start) * 1000

        for task, output in zip(sorted_tasks, outputs):
            results[task.name] = output

        return {
            "execution_mode": "parallel-priority-scheduled",
            "gpu_status": self.get_gpu_status(),
            "total_scheduler_latency_ms": round(total_time, 2),
            "results": results,
        }