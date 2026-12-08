#!/usr/bin/env python3
"""The Office One-Liner Open — make.fun entry.

Writes one office-life one-liner to entry.txt in the output directory
($MAKEFUN_OUTPUT_DIR, default /output).

The joke: every office worker has a file named FINAL_v7 (or FINAL_REAL,
FINAL_final2...). The printer that jams only on that file is not broken —
it is the one coworker who actually reads the filename and calls the lie.
The mechanism is scene-bound: remove the FINAL_v7 filename convention
and the joke dies, which is what makes it fresh rather than generic
printer rage.

Gates (entry rejected, exit 1, if any fails):
  - non-empty
  - not only whitespace
  - single line (no newline or carriage return)
  - at most 280 characters
  - UTF-8 encodable

Deterministic: no network, no randomness, no clock dependence.
"""

import os
import sys

LINE = "The printer only jams on FINAL_v7 — it's the only coworker who reads the filename and calls me a liar."
MAX_CHARS = 280


def validate(line: str) -> str | None:
    """Return an error message if the line fails a gate, else None."""
    if not line:
        return "line is empty"
    if not line.strip():
        return "line is only whitespace"
    if "\n" in line or "\r" in line:
        return "line is not a single line"
    if len(line) > MAX_CHARS:
        return f"line is {len(line)} chars, over the {MAX_CHARS}-char gate"
    try:
        line.encode("utf-8")
    except UnicodeEncodeError as exc:
        return f"line is not UTF-8 encodable: {exc}"
    return None


def main() -> int:
    error = validate(LINE)
    if error is not None:
        print(f"error: {error}", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(LINE + "\n")
    print(f"wrote {path} ({len(LINE)} chars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
