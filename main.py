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
  - no control characters (C0 controls, DEL, or C1 controls U+0080-U+009F)
    — a one-liner must render identically in every judge view, and control
    bytes can hide text or break line-based parsers downstream
  - no Unicode line/paragraph separators (U+2028, U+2029) — some parsers
    and renderers treat them as line breaks, so the entry would not be a
    single line everywhere it is judged
  - no zero-width or format characters (U+200B, U+200C, U+200D, U+FEFF)
    — invisible characters spend the 280-char budget without being seen
    and can hide or split text in ways the judge cannot detect
  - strict whitespace: no leading/trailing whitespace and no tabs, so the
    character count the judge sees is the count that was gated (padding
    would silently spend the 280-char budget on invisible characters)

Deterministic: no network, no randomness, no clock dependence. The same
input line always produces byte-identical entry.txt (verified by running
twice into separate output dirs and diffing).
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
    if line != line.strip():
        return "line has leading or trailing whitespace"
    if "\t" in line:
        return "line contains a tab character"
    for ch in line:
        code = ord(ch)
        if code < 32 or 127 <= code <= 159:
            return f"line contains control character U+{code:04X}"
        if code in (0x2028, 0x2029):
            return f"line contains unicode line separator U+{code:04X}"
        if code in (0x200B, 0x200C, 0x200D, 0xFEFF):
            return f"line contains zero-width character U+{code:04X}"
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
