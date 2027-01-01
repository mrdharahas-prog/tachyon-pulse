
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


def build_dump_command(
    pid, all_threads, native, no_gc, opcodes,
    async_aware, async_mode, blocking
):
    cmd = [
        sys.executable, "-m", "profiling.sampling", "dump"
    ]

    if all_threads:
        cmd.append("-a")
    if native:
        cmd.append("--native")
    if no_gc:
        cmd.append("--no-gc")
    if opcodes:
        cmd.append("--opcodes")
    if async_aware:
        cmd.append("--async-aware")
        cmd.extend(["--async-mode", async_mode])
    if blocking:
        cmd.append("--blocking")

    cmd.append(str(pid))
    return cmd


def main():
    parser = argparse.ArgumentParser(
        prog="profiler.cli",
        description="TachyonPulse: attach to or dump a running Python process",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    # Attach command
    attach = sub.add_parser(
        "attach", help="attach to a running process by PID"
    )
    attach.add_argument("pid", type=int, help="PID of the running Python process")
    attach.add_argument("--duration", type=int, default=10)
    attach.add_argument(
        "--format", choices=["collapsed", "jsonl"], default="collapsed"
    )
    attach.add_argument("--output", default=None)
    attach.add_argument("--async-aware", action="store_true")

    # Dump command
    dump = sub.add_parser(
        "dump", help="dump a running process stack"
    )
    dump.add_argument("pid", type=int, help="PID of the running Python process")
    dump.add_argument("-a", "--all-threads", action="store_true")
    dump.add_argument("--native", action="store_true")
    dump.add_argument("--no-gc", action="store_true")
    dump.add_argument("--opcodes", action="store_true")
    dump.add_argument("--async-aware", action="store_true")
    dump.add_argument(
        "--async-mode", choices=["running", "all"], default="all"
    )
    dump.add_argument("--blocking", action="store_true")

    args = parser.parse_args()

    if sys.version_info < (3, 15):
        print(
            f"[TachyonPulse] ERROR: Python 3.15 is required, "
            f"but this is {sys.version.split()[0]}."
        )
        return 1

    if args.pid <= 0:
        print("[TachyonPulse] ERROR: PID must be a positive integer.")
        return 1

    # Run dump command
    if args.command == "dump":
        cmd = build_dump_command(
            args.pid,
            args.all_threads,
            args.native,
            args.no_gc,
            args.opcodes,
            args.async_aware,
            args.async_mode,
            args.blocking,
        )

        print("[TachyonPulse] Running:", " ".join(cmd))
        result = subprocess.run(cmd)

        if result.returncode != 0:
            print("[TachyonPulse] Dump failed. Check PID and administrator permissions.")
            return result.returncode

        print("[TachyonPulse] Dump completed.")
        return 0

    # Run attach command
    if args.duration <= 0:
        print("[TachyonPulse] ERROR: Duration must be a positive integer.")
        return 1

    ext = "txt" if args.format == "collapsed" else "jsonl"
    output = args.output or f"captures/attach_{args.pid}.{ext}"

    os.makedirs(os.path.dirname(output) or ".", exist_ok=True)

    cmd = build_command(
        args.pid, args.duration, args.format, output, args.async_aware
    )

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
