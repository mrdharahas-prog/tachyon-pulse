import asyncio
import math
import os
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI

# Deliberate global store to simulate a memory leak
_LEAK_STORE: list[bytearray] = []


@asynccontextmanager
async def lifespan(app: FastAPI):
    print(f"[TachyonPulse Target] Worker PID: {os.getpid()} — ready for profiling")
    yield
    _LEAK_STORE.clear()


app = FastAPI(title="TachyonPulse Target Workload Simulator", lifespan=lifespan)


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "pid": os.getpid(),
        "leaked_chunks": len(_LEAK_STORE),
    }


@app.post("/leak")
async def trigger_memory_leak(mb: int = 10):
    """Allocates and retains `mb` megabytes in global memory."""
    chunk = bytearray(mb * 1024 * 1024)
    # Touch pages so the OS commits physical RSS memory
    for i in range(0, len(chunk), 4096):
        chunk[i] = 1
    _LEAK_STORE.append(chunk)
    return {
        "pid": os.getpid(),
        "allocated_mb": mb,
        "total_retained_mb": len(_LEAK_STORE) * mb,
    }


@app.get("/cpu-spike")
def trigger_cpu_spike(duration_sec: float = 2.0):
    """Runs tight math loops in a worker thread to spike CPU utilization."""
    end = time.perf_counter() + duration_sec
    acc = 0.0
    while time.perf_counter() < end:
        acc += math.sqrt(12345.6789) * math.sin(0.54321)
    return {"pid": os.getpid(), "duration_sec": duration_sec, "checksum": round(acc, 4)}


@app.get("/block-loop")
async def trigger_event_loop_block(duration_sec: float = 2.0):
    """Deliberately blocks the asyncio event loop with synchronous sleep."""
    time.sleep(duration_sec)
    return {"pid": os.getpid(), "blocked_sec": duration_sec}
