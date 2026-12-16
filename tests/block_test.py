import json
import os
import time
from fastapi import FastAPI

app = FastAPI()

SIZE = 3_000_000  # bigger number = longer freeze

BIG_TEXT = json.dumps([{"id": i, "name": "hello"} for i in range(SIZE)])

print("My PID is:", os.getpid())


@app.get("/health")
async def health():
    return {"status": "OK"}


@app.get("/block")
async def block():
    start = time.time()
    data = json.loads(BIG_TEXT)
    return {
        "status": "done",
        "items": len(data),
        "seconds_blocked": round(time.time() - start, 2),
    }