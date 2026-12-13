"""
Load generator for TachyonPulse Target Workload Simulator.
Triggers controlled memory leaks, CPU spikes, and event-loop blocks
so the external Python 3.15 Tachyon CLI profiler can capture live stack traces.

Usage:
    python -m simulator.load_runner --url http://127.0.0.1:8000 --rounds 3
"""

import argparse
import time
import urllib.error
import urllib.request


def hit_endpoint(url: str, method: str = "GET") -> tuple[int, str]:
    req = urllib.request.Request(url, method=method)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return resp.status, resp.read().decode("utf-8")
    except urllib.error.URLError as exc:
        return 0, f"Connection error: {exc}"


def run_workload_suite(base_url: str, rounds: int, delay: float) -> None:
    status, health_body = hit_endpoint(f"{base_url}/health")
    if status != 200:
        print(f"[ERROR] Simulator not reachable at {base_url} -> {health_body}")
        return

    print(f"[Connected] {health_body}")

    for idx in range(1, rounds + 1):
        print(f"\n--- Workload Round {idx}/{rounds} ---")

        print("[1/3] Triggering memory allocation (/leak?mb=15)...")
        _, body = hit_endpoint(f"{base_url}/leak?mb=15", method="POST")
        print(f"      Response: {body}")
        time.sleep(delay)

        print("[2/3] Triggering CPU spike (/cpu-spike?duration_sec=2.0)...")
        _, body = hit_endpoint(f"{base_url}/cpu-spike?duration_sec=2.0")
        print(f"      Response: {body}")
        time.sleep(delay)

        print("[3/3] Triggering event-loop block (/block-loop?duration_sec=1.5)...")
        _, body = hit_endpoint(f"{base_url}/block-loop?duration_sec=1.5")
        print(f"      Response: {body}")
        time.sleep(delay)

    print("\n[Done] Workload sequence completed.")


def main() -> None:
    parser = argparse.ArgumentParser(description="TachyonPulse Workload Traffic Generator")
    parser.add_argument("--url", default="http://127.0.0.1:8000", help="Base URL of target FastAPI app")
    parser.add_argument("--rounds", type=int, default=3, help="Number of bottleneck cycles to run")
    parser.add_argument("--delay", type=float, default=1.0, help="Pause in seconds between requests")
    args = parser.parse_args()

    run_workload_suite(args.url.rstrip("/"), args.rounds, args.delay)


if __name__ == "__main__":
    main()