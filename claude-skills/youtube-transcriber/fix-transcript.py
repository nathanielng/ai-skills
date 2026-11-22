#!/usr/bin/env python3
"""
Apply a list of corrections to a transcript, writing a "fixed" copy next to it.

The agent reviews the transcript and writes a corrections file (JSON); this
script applies it deterministically, so no ad-hoc Python is needed each time and
the raw transcript is never modified.

Usage:
    python fix-transcript.py <transcript.md> <corrections.json> [--dry-run]

Corrections file: a JSON list of objects
    {"find": "going though things", "replace": "going through things"}
    {"find": "&#39;", "replace": "'", "count": 2}      # optional expected count
    {"find": "...", "replace": "...", "note": "why"}   # optional note (ignored)

- Matching ignores line-break differences: whitespace in "find" matches any run
  of whitespace (including newlines) in the transcript.
- Every correction must match at least once, and exactly "count" times if given;
  otherwise the script reports the problem and writes nothing.

Output naming:
    {id}-{slug}-claude-transcript.md -> {id}-{slug}-claude-transcript-fixed.md
"""

import json
import re
import sys
from pathlib import Path


def fixed_path(transcript: Path) -> Path:
    stem = transcript.stem
    if stem.endswith("-claude-transcript"):
        return transcript.with_name(f"{stem}-fixed.md")
    return transcript.with_name(f"{stem}-fixed.md")


def build_pattern(find: str) -> re.Pattern:
    tokens = find.split()
    return re.compile(r"\s+".join(re.escape(t) for t in tokens))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 2 or "-h" in sys.argv or "--help" in sys.argv:
        print(__doc__)
        sys.exit(0 if "--help" in sys.argv or "-h" in sys.argv else 1)

    transcript = Path(args[0]).expanduser().resolve()
    corrections_file = Path(args[1]).expanduser().resolve()
    for p in (transcript, corrections_file):
        if not p.exists():
            print(f"Error: file not found: {p}", file=sys.stderr)
            sys.exit(1)

    corrections = json.loads(corrections_file.read_text())
    text = transcript.read_text()

    problems = []
    for i, c in enumerate(corrections, 1):
        find, replace = c.get("find", ""), c.get("replace", "")
        if not find.strip():
            problems.append(f"#{i}: empty 'find'")
            continue
        text, n = build_pattern(find).subn(lambda _m, r=replace: r, text)
        expected = c.get("count")
        if n == 0:
            problems.append(f"#{i}: no match for {find!r}")
        elif expected is not None and n != expected:
            problems.append(f"#{i}: {find!r} matched {n} times, expected {expected}")
        else:
            print(f"  {n}x  {find!r} -> {replace!r}")

    if problems:
        print("Errors (nothing written):", file=sys.stderr)
        for p in problems:
            print(f"  {p}", file=sys.stderr)
        sys.exit(1)

    out = fixed_path(transcript)
    if "--dry-run" in sys.argv:
        print(f"[dry-run] would write {out}")
        return
    out.write_text(text)
    print(f"Saved: {out}")


if __name__ == "__main__":
    main()
