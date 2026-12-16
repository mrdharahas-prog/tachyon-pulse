import argparse
import json
import threading
import time
import urllib.request


def fetch(url, timeout=120):
    start = time.perf_counter()
    with urllib.request.urlopen(url, timeout=timeout) as resp:
        body = resp.read().decode("utf-8")
    return time.perf_counter() - start, body


def main():
    parser = argparse.ArgumentParser(description="Check that /block really blocks /health")
    parser.add_argument("--url", default="http://127.0.0.1:8000")
    parser.add_argument("--items", type=int, default=3_000_000)
    parser.add_argument("--health-delay", type=float, default=0.5)
    args = parser.parse_args()
    base = args.url.rstrip("/")

    print("TachyonPulse blocking check")
    print(f"Server: {base}   items: {args.items}\n")

    try:
        baseline, _ = fetch(f"{base}/health")
    except OSError as exc:
        print(f"ERROR: cannot reach {base}. Is the app running? ({exc})")
        return 1
    print(f"[1/3] /health on its own ............ {baseline:.3f} s")

    print("[2/3] Warm-up: first /block builds the big JSON (can take several seconds)...", end=" ", flush=True)
    fetch(f"{base}/block?items={args.items}")
    print("done")

    print(f"[3/3] Calling /block and, {args.health_delay} s later, /health\n")
    result = {}

    def call_block():
        result["time"], result["body"] = fetch(f"{base}/block?items={args.items}")

    worker = threading.Thread(target=call_block)
    worker.start()
    time.sleep(args.health_delay)
    health_time, _ = fetch(f"{base}/health")
    worker.join()

    server_secs = json.loads(result["body"])["seconds_blocked"]
    print(f"/block  took : {result['time']:.2f} s  (parse time reported by server: {server_secs} s)")
    print(f"/health took : {health_time:.2f} s  (normally {baseline:.3f} s)\n")

    if health_time > max(0.3, baseline * 10):
        print("PASS: /health had to wait while /block was running. The event loop was blocked.")
        return 0
    print("FAIL: /health answered quickly, so the freeze was too short.")
    print("Try a bigger size:  python tests/check_blocking.py --items 4000000")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())