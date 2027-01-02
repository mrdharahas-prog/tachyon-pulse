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

# Technologies Used

- Python 3.15
- FastAPI, Asyncio, Uvicorn
- Tachyon sampling profiler (`profiling.sampling`, built into Python 3.15)
- React, Vite, d3 and d3-flame-graph (dashboard)
- Git and GitHub

# Project Structure

```text
tachyon-pulse/
├── simulator/
│   ├── app.py
│   ├── async_tasks.py
│   ├── blocker_app.py
│   ├── blockers.py
│   ├── hidden.py
│   └── load_runner.py
├── profiler/
│   ├── cli.py
│   ├── dummy_target.py
│   ├── folded_to_tree.py
│   └── verify_capture.py
├── dashboard/           (React + d3-flame-graph flamegraph UI)
├── bench/               (overhead benchmark, PR #8)
├── tests/
│   ├── block_test.py
│   ├── check_blocking.py
│   └── test_folded_to_tree.py
├── async_profiler.py
├── captures/            (local capture output, ignored by Git)
├── .gitignore
├── README.md
└── requirements.txt
```

---

# Week 1 – Development Progress

## 1. Implementation Completed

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
- Options: `--duration`, `--format collapsed|jsonl`, `--output`, `--async-aware`. A `dump` command prints a single stack snapshot.

## 2. Test Results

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
| Samples containing `parse_big_json` | 11,528, about 77% |

The captured call chain was `block` (`blockers.py`) → `parse_big_json` → `json.loads` (JSON decoder).

### Conclusion

The `/health` endpoint was delayed while `/block` was running synchronous JSON parsing, which confirms that a blocking call inside an async endpoint stops the event loop from serving other requests. The sampling profiler, attached from outside by PID, captured stack samples that name the blocking function.

---

# Week 2 – Development Progress

## 1. What was added

| Part | Pull request |
|---|---|
| Flamegraph dashboard (React + d3-flame-graph) in `dashboard/` | #3 |
| Converter `profiler/folded_to_tree.py` (collapsed stacks to flamegraph JSON) with tests | #4 |
| Capture verification `profiler/verify_capture.py` (finds generated JSONL files without a fixed PID) | #5 |
| `dump` command in `profiler/cli.py` | #6 |
| Hidden 50 ms blocking route `simulator/hidden.py` (detection check) | #7 |
| Overhead benchmark script and results | #8 |

Reported by teammates on their own machines: normal and `--async-aware` JSONL captures work, and the async capture contains the coroutine names `async_fanout` and `_fetch_simulated_shard`.

## 2. Converter (`profiler/folded_to_tree.py`)

Reads a collapsed stack file (`frame1;frame2;frame3 COUNT`) and writes the nested JSON (`name`, `value`, `children`) that d3-flame-graph reads.

```
python profiler\folded_to_tree.py captures\chain_test.txt --find parse_big_json
```

- Writes `captures\chain_test.json` next to the input (use `-o` to choose another file).
- `--find <text>` also prints the share of samples whose stack contains that text.
- Test: `python -m tests.test_folded_to_tree`

## 3. Dashboard (`dashboard/`)

Requires Node.js. The page loads `dashboard/public/block.json`.

```
cd dashboard
npm install
npm run dev
```

Open http://localhost:5173. To view a new capture, copy the converter output over `dashboard\public\block.json` (for local viewing only, do not commit it).

## 4. Full chain test (2027-01-02)

Steps (three terminals, `.venv` active; the capture terminal must be opened with **Run as administrator**):

1. Start the app: `python -m uvicorn simulator.app:app --port 8000` (note the PID it prints).
2. Start the capture: `python -m profiler.cli attach <PID> --duration 15 --output captures\chain_test.txt`
3. Right after it starts, load the app: `for /L %i in (1,1,8) do curl.exe -s http://127.0.0.1:8000/block`
4. Convert: `python profiler\folded_to_tree.py captures\chain_test.txt --find parse_big_json`
5. Show it in the dashboard (section 3).

| Measurement | Observed result |
|---|---|
| Samples captured | 14,990 |
| Samples containing `parse_big_json` | 12,250 (81.7%) |
| Dashboard | Flamegraph drawn from this capture; the widest top frames are `blockers.py:parse_big_json:23`, `json.loads` and `JSONDecoder.decode` |

## 5. Detection check: hidden 50 ms sleep (2027-01-02)

`simulator/hidden.py` adds the route `/report`, which calls `time.sleep(0.05)` inside an `async def` (function `build_report`). It blocks the event loop on purpose.

Method: the CLI was attached to the running app while `/report` was called about 1,000 times. The application code was not changed for the profiler.

| Measurement | Observed result |
|---|---|
| Samples captured | 14,711 |
| Samples in `hidden.py:build_report` | 6,964 (47.3%) |
| Frame reported | `hidden.py:build_report:10`, the exact `time.sleep(0.05)` line |

The rest of the samples are the event loop waiting between requests. The first attempt found 0 samples because the load did not overlap the capture; starting the load first fixed this.

## 6. Overhead audit (Neha, PR #8, 2027-01-02)

| Case | Median throughput |
|---|---|
| Baseline (profiler not attached) | 614.3 requests/s |
| TachyonPulse attached | 649.0 requests/s |
| Errors | 0 |

The attached run measured 5.65% higher than the baseline. A profiler cannot make the service faster, so this difference is measurement noise (the app, the load tool and the profiler share one laptop, and the run order can matter). The result shows no measurable slowdown, but the noise (about 5 to 6%) is larger than the 2% target, so this test alone cannot prove a 2% bound. Next step: alternate baseline and profiled runs and report the minimum and maximum of each case.

## 7. Capture verification

Run after generating captures with the CLI:

```
python profiler/cli.py dump <PID> > captures\dump_<PID>.txt
python profiler/verify_capture.py
```

## 8. Still to do

- Week 3: differential analysis (compare two captures and highlight the functions that regressed in CPU time) and live streaming of stack frames over WebSockets to update the flamegraph every 2 seconds.
- Week 4: hung-process snapshots (an automatic dump when a health check times out) and dashboard polish (search filtering, "Event Loop Blocker" alerts, exportable HTML reports).

---

# Run Instructions (Windows)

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

4. Capture stack traces (terminal opened with **Run as administrator**, `.venv` active):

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

6. For the converter and dashboard, see Week 2, sections 2 to 4.

## Version Control

- The blocker work was first developed in a personal repository: https://github.com/suprajah-2812/_TachyonPulse_
- It was then integrated into the team repository: https://github.com/mrdharahas-prog/tachyon-pulse