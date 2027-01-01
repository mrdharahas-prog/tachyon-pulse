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

- Python 3.15
- FastAPI
- Asyncio
- Uvicorn
- JSON
- Tachyon sampling profiler (`profiling.sampling`, built into Python 3.15)
- Git and GitHub

## 2. Project Structure

```text
tachyon-pulse/
├── simulator/
│   ├── app.py
│   ├── async_tasks.py
│   ├── blocker_app.py
│   ├── blockers.py
│   └── load_runner.py
├── profiler/
│   ├── cli.py
│   ├── dummy_target.py
│   └── verify_capture.py
├── tests/
│   ├── block_test.py
│   └── check_blocking.py
├── async_profiler.py
├── captures/            (local capture output, ignored by Git)
├── .gitignore
├── README.md
└── requirements.txt
```

## 3. Implementation Completed

### Target application (simulator)
- FastAPI application with a health-check endpoint (`/health`) and a blocking endpoint (`/block`), plus memory-leak and CPU-spike endpoints in `simulator/app.py`.

### Blocking workload simulation (`simulator/blockers.py`)
- `/block` builds a large JSON text (3,000,000 items, about 100.9 MB) and parses it synchronously with `json.loads()` inside an `async def` endpoint.
- The blocking call is in its own function, `parse_big_json`, so profiler output names it clearly.
- The size can be changed with the `items` query parameter (limited to 1,000 – 5,000,000), for example `/block?items=1000000`.

### Testing (`tests/check_blocking.py`)
- Measures `/health` on its own, then calls `/block` and `/health` at the same time, and prints PASS if `/health` was delayed by the blocking call.

### Profiler command-line tool (`profiler/cli.py`)
- Runs Python 3.15's built-in Tachyon sampler (`python -m profiling.sampling attach`) against a running process by PID.
- Options: `--duration`, `--format collapsed|jsonl`, `--output`, `--async-aware`.

## 4. Test Results

### A. Blocking check on the standalone blocker app (first run)

| Test | Observed result |
|---|---|
| `/health` on its own | 0.188 s |
| `/block` total time | 4.30 s |
| JSON parsing time (reported by server) | 3.79 s |
| `/health` while `/block` was running | 3.80 s |
| Result | PASS |

### B. Blocking check on the integrated repository (2026-12-17)

| Test | Observed result |
|---|---|
| `/health` on its own | 0.109 s |
| `/block` total time | 4.45 s |
| JSON parsing time (reported by server) | 3.83 s |
| `/health` while `/block` was running | 3.95 s |
| Result | PASS |

### C. Stack-trace capture with the CLI (2026-12-17)

Command: `python -m profiler.cli attach <PID> --duration 15 --output captures\block.txt`, while `/block` was called repeatedly.

| Measurement | Observed result |
|---|---|
| Samples captured | 15,000 in 15.00 s (about 1,000 per second) |
| Samples containing `parse_big_json` | 11,528 (6,989 + 4,538 + 1), about 77% |

The captured call chain was `block` (`blockers.py`) → `parse_big_json` → `json.loads` (JSON decoder).

### Conclusion

The `/health` endpoint was delayed while `/block` was running synchronous JSON parsing, which confirms that a blocking call inside an async endpoint stops the event loop from serving other requests. The sampling profiler, attached from outside by PID, captured stack samples that name the blocking function.

## 5. Not Yet Verified

- `--async-aware` capture through our CLI.
- JSONL capture through our CLI on the integrated repository.
- `profiler/verify_capture.py`, which checks fixed file names (one of them contains a hardcoded PID).

## 6. Version Control

- The blocker work was first developed in a personal repository: https://github.com/suprajah-2812/_TachyonPulse_
- It was then integrated into the team repository: https://github.com/mrdharahas-prog/tachyon-pulse

## 7. Run and Verification Instructions (Windows)

Requires Python 3.15. The profiler and the target application must use the same Python 3.15 version.

1. Set up:

   ```
   git clone https://github.com/mrdharahas-prog/tachyon-pulse.git
   cd tachyon-pulse
   py -3.15 -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. Start the target application (do not use `--reload`). It prints its PID at startup. Keep this terminal running:

   ```
   uvicorn simulator.app:app --port 8000
   ```

3. Check that `/block` blocks the event loop (second terminal, `.venv` active). Expected result: PASS.

   ```
   python tests/check_blocking.py
   ```

4. Capture stack traces. Use a terminal opened with **Run as administrator** (needed on Windows to read another process's memory), with `.venv` active:

   ```
   python -m profiler.cli attach <PID> --duration 15 --output captures\block.txt
   ```

   Right after starting it, keep the application busy from another terminal:

   ```
   for /L %i in (1,1,8) do curl.exe -s http://127.0.0.1:8000/block
   ```

5. Check that the capture names the blocking function:

   ```
   findstr parse_big_json captures\block.txt
   ```

**Week 1 Status:** The integrated Week 1 prototype is verified: the blocking endpoint blocks the event loop (PASS), and our CLI captured stack samples that name the blocking function. Async-aware capture and capture verification are still in progress.
## Capture Verification
Run the verification script after generating captures with the CLI:
``powershell
python profiler/cli.py dump <PID> > captures\dump_<PID>.txt
python profiler/verify_capture.py
``
