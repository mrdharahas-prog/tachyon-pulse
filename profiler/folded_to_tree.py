"""Convert Tachyon collapsed (folded) stacks into the nested JSON tree
that d3-flame-graph reads: {"name": ..., "value": ..., "children": [...]}.

Each input line looks like:  frame1;frame2;frame3 80
(the stack, then a space, then how many samples were in that stack).
Frame names can contain spaces (for example "<frozen runpy>"), so the
count is split off at the LAST space, and the stack is split at ";".
"""

import argparse
import json
import sys
from pathlib import Path


def parse_line(line):
    """Return (frames, count) for one folded line, or None if it is not valid."""
    line = line.strip()
    if not line:
        return None
    stack_text, sep, count_text = line.rpartition(" ")
    if not sep or not count_text.isdigit():
        return None
    frames = [frame for frame in stack_text.split(";") if frame]
    if not frames:
        return None
    return frames, int(count_text)


def build_tree(lines, find=None):
    """Build the tree. Returns (tree, total_samples, skipped_lines, found_samples)."""
    root = {"name": "root", "value": 0, "children": {}}
    skipped = 0
    found = 0
    for line in lines:
        parsed = parse_line(line)
        if parsed is None:
            if line.strip():
                skipped += 1
            continue
        frames, count = parsed
        root["value"] += count
        if find and any(find in frame for frame in frames):
            found += count
        node = root
        for frame in frames:
            child = node["children"].get(frame)
            if child is None:
                child = {"name": frame, "value": 0, "children": {}}
                node["children"][frame] = child
            child["value"] += count
            node = child
    return root, root["value"], skipped, found


def to_plain(node):
    """Turn the working tree (children in a dict) into d3-flame-graph's format."""
    return {
        "name": node["name"],
        "value": node["value"],
        "children": [to_plain(child) for child in node["children"].values()],
    }


def main():
    parser = argparse.ArgumentParser(
        description="Convert a Tachyon collapsed-stack file to flamegraph JSON."
    )
    parser.add_argument("input", help="collapsed stack file, e.g. captures/block.txt")
    parser.add_argument("-o", "--output", help="JSON file to write (default: same name, .json)")
    parser.add_argument("--find", help="also report the share of samples whose stack contains this text")
    args = parser.parse_args()

    in_path = Path(args.input)
    if not in_path.is_file():
        print(f"ERROR: file not found: {in_path}")
        return 1
    out_path = Path(args.output) if args.output else in_path.with_suffix(".json")

    with in_path.open(encoding="utf-8", errors="replace") as handle:
        tree, total, skipped, found = build_tree(handle, find=args.find)

    if total == 0:
        print("ERROR: no valid lines found. Is this a collapsed stack file?")
        return 1

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(to_plain(tree)), encoding="utf-8")

    print(f"Read {in_path}")
    print(f"Total samples : {total:,}")
    if skipped:
        print(f"Skipped lines : {skipped} (not in 'stack count' format)")
    if args.find:
        print(f"Samples with '{args.find}' : {found:,} ({found / total * 100:.1f}%)")
    print(f"Wrote {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())