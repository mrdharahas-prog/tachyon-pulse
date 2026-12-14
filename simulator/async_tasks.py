"""
Asyncio workload router for TachyonPulse Target Workload Simulator (Member 1).
Provides realistic concurrent coroutine trees and async memory allocations
so Python 3.15's --async-aware sampling profiler can trace await chains.
"""

import asyncio
import os
import random
from fastapi import APIRouter

router = APIRouter(prefix="/async", tags=["async-workloads"])

_ASYNC_BUFFER: list[bytes] = []


async def _fetch_simulated_shard(shard_id: int, delay_ms: int) -> dict:
    """Simulates an async I/O shard call with controlled jitter."""
    await asyncio.sleep(delay_ms / 1000.0)
    payload = os.urandom(64 * 1024)  # 64 KB temporary buffer
    return {
        "shard_id": shard_id,
        "latency_ms": delay_ms,
        "checksum": sum(payload[:128]),
    }


@router.get("/fanout")
async def async_fanout(tasks: int = 8, max_delay_ms: int = 250):
    """Spawns concurrent asyncio tasks via gather() to create deep async call stacks."""
    tasks = max(1, min(tasks, 50))
    coros = [
        _fetch_simulated_shard(i, random.randint(20, max_delay_ms))
        for i in range(tasks)
    ]
    results = await asyncio.gather(*coros)
    return {
        "pid": os.getpid(),
        "completed_tasks": len(results),
        "results": results,
    }


@router.post("/retain-buffer")
async def async_retain_buffer(kb: int = 512):
    """Asynchronously allocates and retains `kb` kilobytes across yields."""
    kb = max(64, min(kb, 10240))
    await asyncio.sleep(0.05)
    block = os.urandom(kb * 1024)
    _ASYNC_BUFFER.append(block)
    return {
        "pid": os.getpid(),
        "retained_blocks": len(_ASYNC_BUFFER),
        "total_kb": sum(len(b) for b in _ASYNC_BUFFER) // 1024,
    }


@router.post("/clear-buffer")
async def async_clear_buffer():
    """Releases all retained async buffers."""
    cleared = len(_ASYNC_BUFFER)
    _ASYNC_BUFFER.clear()
    return {"pid": os.getpid(), "cleared_blocks": cleared}