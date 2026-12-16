import argparse
import os
import subprocess
import sys


def build_command(pid, duration, fmt, output, async_aware):
    cmd = [
        sys.executable, "-m", "profiling.sampling", "attach",
        "-d", str(duration), f"--{fmt}", "-o", output,
    ]
    if async_aware:
        cmd.append("--async-aware")
    cmd.append(str(pid))
    return cmd


def main():
    parser = argparse.ArgumentParser(
        prog="profiler.cli",
        description="TachyonPulse: attach to a running Python process (uses Python 3.15 Tachyon)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    attach = sub.add_parser("attach", help="attach to a running process by PID")
    attach.add_argument("pid", type=int, help="PID of the running Python process")
    attach.add_argument("--duration", type=int, default=10, help="seconds to sample")
    attach.add_argument("--format", choices=["collapsed", "jsonl"], default="collapsed")
    attach.add_argument("--output", default=None, help="file to save the capture in")
    attach.add_argument("--async-aware", action="store_true", help="include asyncio task stacks")

    args = parser.parse_args()

    if sys.version_info < (3, 15):
        print(f"[TachyonPulse] ERROR: Python 3.15 is required, but this is {sys.version.split()[0]}.")
        return 1

    ext = "txt" if args.format == "collapsed" else "jsonl"
    output = args.output or f"captures/attach_{args.pid}.{ext}"
    os.makedirs(os.path.dirname(output) or ".", exist_ok=True)

    cmd = build_command(args.pid, args.duration, args.format, output, args.async_aware)
    print("[TachyonPulse] Running:", " ".join(cmd))
    result = subprocess.run(cmd)

    if result.returncode != 0:
        print("[TachyonPulse] The capture failed. Check these three things:")
        print("  1. Is this terminal opened with 'Run as administrator'?")
        print("  2. Is the PID correct and is that program still running?")
        print("  3. Is the target running the same Python 3.15 as this tool?")
        return result.returncode

    print(f"[TachyonPulse] Saved {output}")
    print("[TachyonPulse] Detached.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())