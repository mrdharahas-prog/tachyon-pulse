import math
import os
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI
from simulator.blockers import router as blockers_router
# If the variable in async_tasks.py is named `router`:
from simulator.async_tasks import router as async_router

# (Or if it is already named `async_router`:)
from simulator.async_tasks import async_router

_LEAK_STORE: list[bytearray] = []


@asynccontextmanager
async def lifespan(app: FastAPI):
    print(f"[TachyonPulse Target] Worker PID: {os.getpid()} — ready for profiling")
    yield
    _LEAK_STORE.clear()


app = FastAPI(title="TachyonPulse Target Workload Simulator", lifespan=lifespan)
app.include_router(blockers_router)
app.include_router(async_router)


@app.get("/health")
async def health():
    return {"status": "OK", "pid": os.getpid()}


@app.get("/leak")
@app.post("/leak")
async def trigger_memory_leak():
    """Appends ~1 MB to global memory on every visit."""
    chunk = bytearray(1024 * 1024)
    for i in range(0, len(chunk), 4096):
        chunk[i] = 1
    _LEAK_STORE.append(chunk)
    return {
        "pid": os.getpid(),
        "leaked_mb": len(_LEAK_STORE),
    }


@app.get("/cpu")
def trigger_cpu_spike():
    """Runs a busy CPU calculation for ~3 seconds."""
    end = time.perf_counter() + 3.0
    acc = 0.0
    while time.perf_counter() < end:
        acc += math.sqrt(12345.6789) * math.sin(0.54321)
    return {"pid": os.getpid(), "duration_sec": 3.0, "checksum": round(acc, 4)}