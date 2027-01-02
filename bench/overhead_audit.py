"""Overhead audit: measure requests per second of a running service.

Run it once WITHOUT TachyonPulse attached (baseline), and once WITH it
attached (profiled). Then compare the two medians.

Example:
    python bench/overhead_audit.py --label baseline --runs 5
    python bench/overhead_audit.py --label profiled --runs 5 --baseline 1234.5
"""

import argparse
import http.client
import statistics
import threading
import time
from urllib.parse import urlparse


def worker(host, port, path, stop_time, counts, errors, index):
    """Send requests in a loop until stop_time. Count the good ones."""
    done = 0
    bad = 0
    conn = http.client.HTTPConnection(host, port, timeout=10)
    while time.perf_counter() < stop_time:
        try:
            conn.request("GET", path)
            response = conn.getresponse()
            response.read()
            if response.status == 200:
                done += 1
            else:
                bad += 1
        except Exception:
            bad += 1
            conn.close()
            conn = http.client.HTTPConnection(host, port, timeout=10)
    conn.close()
    counts[index] = done
    errors[index] = bad


def run_once(url, seconds, clients):
    """One timed run. Returns (requests_per_second, errors)."""
    parsed = urlparse(url)
    host = parsed.hostname
    port = parsed.port or 80
    path = parsed.path or "/"
    counts = [0] * clients
    errors = [0] * clients
    start = time.perf_counter()
    stop_time = start + seconds
    threads = [
        threading.Thread(
            target=worker,
            args=(host, port, path, stop_time, counts, errors, i),
        )
        for i in range(clients)
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    elapsed = time.perf_counter() - start
    return sum(counts) / elapsed, sum(errors)


def main():
    parser = argparse.ArgumentParser(description="Measure requests per second.")
    parser.add_argument("--url", default="http://127.0.0.1:8000/health")
    parser.add_argument("--label", default="run", help="name for this test, e.g. baseline or profiled")
    parser.add_argument("--seconds", type=float, default=10, help="length of each run")
    parser.add_argument("--warmup", type=float, default=2, help="seconds of warm-up before measuring")
    parser.add_argument("--runs", type=int, default=5, help="how many timed runs")
    parser.add_argument("--clients", type=int, default=8, help="parallel clients")
    parser.add_argument("--baseline", type=float, help="baseline median (requests/s) to compare against")
    args = parser.parse_args()

    print(f"[{args.label}] {args.url}  clients={args.clients}  runs={args.runs} x {args.seconds}s")

    if args.warmup > 0:
        run_once(args.url, args.warmup, args.clients)

    rates = []
    total_errors = 0
    for number in range(1, args.runs + 1):
        rate, errors = run_once(args.url, args.seconds, args.clients)
        rates.append(rate)
        total_errors += errors
        print(f"  run {number}: {rate:,.1f} requests/s  (errors: {errors})")

    median = statistics.median(rates)
    print(f"[{args.label}] median = {median:,.1f} requests/s   "
          f"min = {min(rates):,.1f}   max = {max(rates):,.1f}   errors = {total_errors}")

    if args.baseline:
        drop = (args.baseline - median) / args.baseline * 100
        print(f"Throughput change vs baseline {args.baseline:,.1f}: {drop:+.2f}% drop")
        print("RESULT: under 2%" if drop < 2 else "RESULT: 2% or more")


if __name__ == "__main__":
    main()
