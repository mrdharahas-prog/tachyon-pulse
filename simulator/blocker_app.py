import os
from contextlib import asynccontextmanager

from fastapi import FastAPI

from simulator.blockers import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    print(f"[Blocker test app] Worker PID: {os.getpid()} - ready for profiling")
    yield


app = FastAPI(title="Blocker test app (Member 2)", lifespan=lifespan)
app.include_router(router)


@app.get("/health")
async def health():
    return {"status": "ok", "pid": os.getpid()}