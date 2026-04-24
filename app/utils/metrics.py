import time
import torch


def now():
    return time.perf_counter()


def elapsed_ms(start_time):
    return round((time.perf_counter() - start_time) * 1000, 2)


def estimate_throughput(items_processed: int, latency_ms: float):
    if latency_ms <= 0:
        return 0

    seconds = latency_ms / 1000
    return round(items_processed / seconds, 2)


def gpu_metrics():
    if not torch.cuda.is_available():
        return {
            "gpu_available": False,
            "device": "cpu",
        }

    return {
        "gpu_available": True,
        "device": "cuda",
        "gpu_name": torch.cuda.get_device_name(0),
        "allocated_memory_mb": round(torch.cuda.memory_allocated(0) / 1024**2, 2),
        "reserved_memory_mb": round(torch.cuda.memory_reserved(0) / 1024**2, 2),
    }