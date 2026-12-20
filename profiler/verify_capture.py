
import json
from pathlib import Path

project_dir = Path(__file__).resolve().parent.parent
capture_dir = project_dir / "captures"

print("TachyonPulse Capture Verification")
print("-" * 40)


def load_jsonl(file_path):
    records = []

    with file_path.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                records.append(json.loads(line))

    return records


# 1. Find all generated JSONL capture files
jsonl_files = sorted(capture_dir.glob("*.jsonl"))

normal_found = False
async_found = False

for file_path in jsonl_files:
    try:
        records = load_jsonl(file_path)
        content = json.dumps(records)

        # Identify async captures using actual coroutine names
        if "async_fanout" in content and "_fetch_simulated_shard" in content:
            async_found = True
            print(f"Async-Aware Capture: SUCCESS ({file_path.name})")
            print("Found: async_fanout and _fetch_simulated_shard")

        else:
            normal_found = True
            print(f"Normal Attach JSONL: SUCCESS ({file_path.name})")
            print("Total records:", len(records))

    except Exception as error:
        print(f"INVALID JSONL: {file_path.name}")
        print("Error:", error)

if not jsonl_files:
    print("JSONL Captures: NOT FOUND")

if not normal_found:
    print("Normal Attach JSONL: NOT FOUND")

if not async_found:
    print("Async-Aware Capture: NOT FOUND")


# 2. Find actual stack dump files without hardcoded PID
dump_files = sorted(capture_dir.glob("dump_*.txt"))

if dump_files:
    for dump_file in dump_files:
        try:
            raw_data = dump_file.read_bytes()
            content = ""

            for encoding in ("utf-16", "utf-8-sig", "utf-8"):
                try:
                    content = raw_data.decode(encoding)
                    break
                except UnicodeDecodeError:
                    continue

            if "Stack dump for PID" in content:
                print(f"Stack Dump TXT: SUCCESS ({dump_file.name})")
            else:
                print(f"Stack Dump TXT: CHECK FAILED ({dump_file.name})")

        except Exception as error:
            print(f"Stack Dump TXT: INVALID ({dump_file.name})")
            print("Error:", error)
else:
    print("Stack Dump TXT: NOT FOUND")
