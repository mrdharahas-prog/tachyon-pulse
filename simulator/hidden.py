import time

from fastapi import APIRouter

router = APIRouter()


@router.get("/report")
async def build_report():
    time.sleep(0.05)  # hidden 50 ms blocking call
    return {"status": "ok"}