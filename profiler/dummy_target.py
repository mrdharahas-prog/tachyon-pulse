import asyncio
import os
import time
import threading


def background_task():
    while True:
        print("Background thread running...")
        time.sleep(5)


async def async_task():
    while True:
        print("Async task running...")
        await asyncio.sleep(3)


async def main():
    print("TachyonPulse Dummy Target Started")
    print("Process ID:", os.getpid())

    thread = threading.Thread(
        target=background_task,
        daemon=True
    )

    thread.start()

    await async_task()


if __name__ == "__main__":
    asyncio.run(main())