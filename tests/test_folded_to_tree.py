from profiler.folded_to_tree import build_tree, parse_line, to_plain

SAMPLE = [
    "tid:1;<frozen runpy>:_run;app.py:serve:10;blockers.py:block:33;blockers.py:parse_big_json:23;json:loads:371 80",
    "tid:1;<frozen runpy>:_run;app.py:serve:10;blockers.py:block:33;send_reply:5 5",
    "tid:1;<frozen runpy>:_run;idle:1 15",
]


def find(node, name):
    if node["name"] == name:
        return node
    for child in node["children"]:
        hit = find(child, name)
        if hit:
            return hit
    return None


def main():
    # a frame with a space inside must not break the parsing
    frames, count = parse_line(SAMPLE[0])
    assert frames[1] == "<frozen runpy>:_run" and count == 80

    # bad lines are ignored
    assert parse_line("") is None
    assert parse_line("no count here") is None

    tree, total, skipped, found = build_tree(SAMPLE, find="parse_big_json")
    assert total == 100 and skipped == 0 and found == 80

    plain = to_plain(tree)
    assert plain["name"] == "root" and plain["value"] == 100
    assert find(plain, "app.py:serve:10")["value"] == 85
    assert find(plain, "blockers.py:parse_big_json:23")["value"] == 80
    assert find(plain, "idle:1")["value"] == 15

    print("All converter checks passed.")


if __name__ == "__main__":
    main()