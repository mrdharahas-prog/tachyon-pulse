# TachyonPulse

Zero-overhead production async and thread profiler for Python applications.

## Overview
TachyonPulse is a lightweight runtime instrumentation toolkit designed to monitor `asyncio` event-loop lag, coroutine execution latency, and multi-threaded lock contention with minimal CPU overhead.

## Planned Architecture
- **Async Event-Loop Sampler:** Non-blocking coroutine timing and event-loop stall detection.
- **Thread Contention Tracker:** Monitors thread states, GIL/lock wait times, and blocking calls.
- **Ring-Buffer Telemetry Exporter:** Lock-free in-memory metrics buffering with JSON/CLI reporting.
- **Benchmark Harness:** Synthetic async and multi-threaded workloads to verify near-zero overhead.



# TachyonPulse

**Zero-overhead production async and thread profiler for Python applications.**

## Overview

TachyonPulse is a lightweight runtime instrumentation toolkit designed to monitor `asyncio` event-loop lag, coroutine execution latency, and multi-threaded lock contention with minimal CPU overhead.

The project focuses on identifying application performance issues such as blocking operations, event-loop delays, and thread contention.

## Planned Architecture

- **Async Event-Loop Sampler:** Non-blocking coroutine timing and event-loop stall detection.
- **Thread Contention Tracker:** Monitors thread states, GIL/lock wait times, and blocking calls.
- **Ring-Buffer Telemetry Exporter:** Lock-free in-memory metrics buffering with JSON/CLI reporting.
- **Benchmark Harness:** Synthetic async and multi-threaded workloads to verify near-zero overhead.

---

# Week 1 – Development Progress

## 1. Technologies Used

- Python
- FastAPI
- Asyncio
- Uvicorn
- JSON
- Git and GitHub

## 2. Project Structure

```text
TachyonPulse/
├── simulator/
│   ├── blocker_app.py
│   └── blockers.py
├── tests/
│   ├── block_test.py
│   └── check_blocking.py
├── .gitignore
└── requirements.txt
```

## 3. Implementation Completed

### FastAPI Application
- Created a FastAPI application.
- Added a health-check endpoint (`/health`).
- Added a blocking endpoint (`/block`).

### Blocking Workload Simulation
- Implemented synchronous JSON parsing using `json.loads()`.
- Generated a large JSON payload to simulate a blocking operation.
- Measured the time taken by the blocking operation.

### Testing
- Created test scripts to verify the blocking behaviour.
- Tested the health endpoint while the blocking operation was running.
- Observed the delay caused by synchronous execution.

## 4. Test Results

| Test | Observed Result |
|---|---|
| Health endpoint | 0.188 seconds |
| Blocking endpoint | 4.30 seconds |
| JSON parsing time | 3.79 seconds |
| Health endpoint during blocking | 3.80 seconds |
| Event-loop blocking verification | PASS |

### Test Conclusion

The `/health` endpoint was delayed while the `/block` endpoint was executing synchronous JSON parsing.

This confirmed that a blocking operation inside an async endpoint can prevent the event loop from handling other requests promptly.

## 5. Version Control

- Initialized a Git repository.
- Created the initial project commit.
- Connected the local project to GitHub.
- Successfully pushed the initial code to the `main` branch.

**Personal development repository:**  
https://github.com/suprajah-2812/_TachyonPulse_

---

**Week 1 Status:** Initial blocking workload simulator and event-loop blocking verification implemented and pushed to GitHub.

## 6. Week 1 – Run and Verification Instructions

The complete setup, application startup, event-loop blocking test, and profiler capture instructions will be documented after verifying the integrated team's code and CLI commands.

The instructions will cover:

- Python 3.15 environment setup.
- Installing project dependencies.
- Starting the target application.
- Testing the `/block` endpoint.
- Attaching the Tachyon profiler to the running process.
- Saving and verifying stack-trace captures.