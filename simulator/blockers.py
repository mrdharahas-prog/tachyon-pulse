import json
import os
import time

from fastapi import APIRouter

router = APIRouter()

_JSON_CACHE: dict[int, str] = {}


def _get_json_text(items: int) -> str:
    """Build the big JSON text once per size, then reuse it."""
    if items not in _JSON_CACHE:
        _JSON_CACHE[items] = json.dumps(
            [{"id": i, "name": "hello"} for i in range(items)]
        )
    return _JSON_CACHE[items]


def parse_big_json(text: str):
    """The slow, synchronous call. This is what the profiler should catch."""
    return json.loads(text)


@router.get("/block")
async def block(items: int = 3_000_000):
    """Freezes the event loop by parsing a huge JSON text inside async def."""
    items = max(1_000, min(items, 5_000_000))
    text = _get_json_text(items)

    start = time.perf_counter()
    data = parse_big_json(text)
    elapsed = time.perf_counter() - start

    return {
        "pid": os.getpid(),
        "items": len(data),
        "json_size_mb": round(len(text) / 1_000_000, 1),
        "seconds_blocked": round(elapsed, 2),
    }


