import json
from pathlib import Path

# Project folder and captures folder
project_dir = Path(__file__).resolve().parent.parent
capture_dir = project_dir / "captures"

attach_file = capture_dir / "attach_normal.jsonl"
async_file = capture_dir / "attach_async.jsonl"
dump_file = capture_dir / "dump_8520.txt"

print("TachyonPulse Capture Verification")
print("-" * 40)


def load_jsonl(file_path):
    records = []
    with file_path.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                records.append(json.loads(line))
    return records


# 1. Check normal attach output
if attach_file.exists():
    try:
        records = load_jsonl(attach_file)
        print("Normal Attach JSONL: SUCCESS")
        print("Total records:", len(records))
    except Exception as error:
        print("Normal Attach JSONL: INVALID")
        print("Error:", error)
else:
    print("Normal Attach JSONL: NOT FOUND")


# 2. Check async-aware output
if async_file.exists():
    try:
        records = load_jsonl(async_file)
        content = json.dumps(records)

        if "main" in content and "async_task" in content:
            print("Async-Aware Capture: SUCCESS")
            print("Found: main and async_task")
        else:
            print("Async-Aware Capture: CHECK FAILED")

    except Exception as error:
        print("Async-Aware Capture: INVALID")
        print("Error:", error)
else:
    print("Async-Aware Capture: NOT FOUND")


# 3. Check stack dump
if dump_file.exists():
    raw_data = dump_file.read_bytes()

    for encoding in ("utf-16", "utf-8-sig", "utf-8"):
        try:
            content = raw_data.decode(encoding)
            break
        except UnicodeDecodeError:
            content = ""

    if "Stack dump for PID" in content:
        print("Stack Dump TXT: SUCCESS")
    else:
        print("Stack Dump TXT: CHECK FAILED")
else:
    print("Stack Dump TXT: NOT FOUND")