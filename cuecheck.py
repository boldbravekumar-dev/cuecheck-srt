"""Check UTF-8 SubRip captions without sending them anywhere."""
import argparse
import json
import re
import sys
from pathlib import Path

TIME = r"(\d{2,}):([0-5]\d):([0-5]\d),(\d{3})"
SPAN = re.compile(TIME + r"\s*-->\s*" + TIME, re.ASCII)


def milliseconds(parts):
    h, m, s, ms = map(int, parts)
    return ((h * 60 + m) * 60 + s) * 1000 + ms


def check(text, min_gap=0):
    text = text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n").strip()
    if not text:
        return [{"block": 0, "issue": "empty_file"}]
    issues = []
    latest_end = previous_start = None
    for i, block in enumerate(re.split(r"\n(?:[ \t]*\n)+", text), 1):
        lines = block.splitlines()
        def report(issue, **details):
            issues.append(dict(block=i, issue=issue, **details))
        if lines[0].strip() != str(i):
            report("unexpected_index")
        if lines[0].strip().isascii() and lines[0].strip().isdigit():
            lines.pop(0)
        match = SPAN.fullmatch(lines[0].strip()) if lines else None
        if not match:
            report("invalid_timing")
            continue
        if not any(line.strip() for line in lines[1:]):
            report("missing_text")
        if any(SPAN.fullmatch(line.strip()) for line in lines[1:]):
            report("missing_separator")
        start = milliseconds(match.groups()[:4])
        end = milliseconds(match.groups()[4:])
        if end <= start:
            report("nonpositive_duration")
            continue
        if previous_start is not None and start < previous_start:
            report("out_of_order")
        elif latest_end is not None:
            gap = start - latest_end
            if gap < 0:
                report("overlap", ms=-gap)
            elif gap < min_gap:
                report("short_gap", ms=gap)
        previous_start = start
        latest_end = max(latest_end or 0, end)
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--min-gap", type=int, default=0, help="minimum gap in milliseconds")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if args.min_gap < 0:
        parser.error("gap must be nonnegative")
    try:
        issues = check(args.file.read_text(encoding="utf-8-sig"), args.min_gap)
    except (OSError, UnicodeError) as exc:
        print(exc, file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(issues))
    else:
        for item in issues:
            detail = f" ({item['ms']} ms)" if "ms" in item else ""
            print(f"Block {item['block']}: {item['issue']}{detail}")
        print(f"{len(issues)} issue(s)")
    return int(bool(issues))


if __name__ == "__main__":
    sys.exit(main())
