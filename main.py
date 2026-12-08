#!/usr/bin/env python3
"""The Office One-Liner Open: make.fun entry program.

Writes a single office-life one-liner into entry.txt inside the output
directory named by MAKEFUN_OUTPUT_DIR (falling back to /output).

Why this line: FINAL_v7 is the filename every office worker has shipped
at least once, usually right before FINAL_v8. A printer that jams only
on that one file stops looking broken and starts looking like the one
coworker who actually read the name and spotted the lie. The joke is
bound to that scene: take the filename away and nothing is left, which
is exactly what separates it from generic printer complaints.

Before anything is written, the line has to clear every gate below.
Failing any gate exits nonzero and writes nothing:

* between 1 and 280 characters long
* not empty and not made only of whitespace
* one line only: no newline, no carriage return
* no leading or trailing whitespace, and no tab characters, so the
  character count a judge sees is the count that was checked
* no control characters: nothing below U+0020, no DEL (U+007F), and
  no C1 controls (U+0080 to U+009F), because control bytes can hide
  text or break line-based readers downstream
* no Unicode line or paragraph separators (U+2028, U+2029): some
  renderers treat them as line breaks, so the entry would stop being
  a single line in those views
* no zero-width or format characters (U+200B, U+200C, U+200D,
  U+FEFF): invisible characters spend the 280-character budget
  without being seen and can split or conceal text
* no bidirectional control characters (U+202A to U+202E and U+2066
  to U+2069): they reorder how text renders without changing the
  bytes, so a judge could read a different line than the one that
  was checked
* encodable as UTF-8

The program is deterministic: no network access, no randomness, no
dependence on the clock. Running it twice into two different output
directories produces byte-identical entry.txt files.
"""

import os
import sys

ENTRY_LINE = (
    "The printer only jams on FINAL_v7 — it's the only coworker "
    "who reads the filename and calls me a liar."
)
MAX_LENGTH = 280

LINE_SEPARATORS = {0x2028, 0x2029}
ZERO_WIDTH = {0x200B, 0x200C, 0x200D, 0xFEFF}
BIDI_CONTROLS = set(range(0x202A, 0x202F)) | set(range(0x2066, 0x206A))


def check_line(line):
    """Return a short reason string when the line fails a gate, else None."""
    if len(line) == 0:
        return "the line is empty"
    if len(line.strip()) == 0:
        return "the line is only whitespace"
    if len(line) > MAX_LENGTH:
        return "the line is %d chars, over the %d-char gate" % (
            len(line),
            MAX_LENGTH,
        )
    if "\n" in line or "\r" in line:
        return "the line spans more than one line"
    if line != line.strip():
        return "the line has leading or trailing whitespace"
    if "\t" in line:
        return "the line contains a tab"
    for char in line:
        code = ord(char)
        if code < 0x20 or 0x7F <= code <= 0x9F:
            return "control character U+%04X is not allowed" % code
        if code in LINE_SEPARATORS:
            return "unicode line separator U+%04X is not allowed" % code
        if code in ZERO_WIDTH:
            return "zero-width character U+%04X is not allowed" % code
        if code in BIDI_CONTROLS:
            return "bidirectional control U+%04X is not allowed" % code
    try:
        line.encode("utf-8")
    except UnicodeEncodeError as err:
        return "the line is not UTF-8 encodable: %s" % err
    return None


def main():
    problem = check_line(ENTRY_LINE)
    if problem is not None:
        sys.stderr.write("error: %s\n" % problem)
        return 1
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    target = os.path.join(output_dir, "entry.txt")
    with open(target, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(ENTRY_LINE + "\n")
    sys.stdout.write("wrote %s (%d chars)\n" % (target, len(ENTRY_LINE)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
