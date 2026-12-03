#!/usr/bin/env python3
"""The One Percent Excuse.

Reads entry.txt, checks the house gate (1-200 characters, a single
line, not only whitespace), writes the entry to /output/entry.txt
and prints it. Python 3 standard library only, no network.
"""

import os
import sys

ENTRY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.txt")


def main() -> int:
    with open(ENTRY_FILE, "r", encoding="utf-8") as f:
        text = f.read().strip()

    if not text:
        print("entry is empty", file=sys.stderr)
        return 1
    if "\n" in text:
        print("entry must be a single line", file=sys.stderr)
        return 1
    if not 1 <= len(text) <= 200:
        print("entry is %d chars, gate is 1-200" % len(text), file=sys.stderr)
        return 1

    output = "/output/entry.txt"
    try:
        os.makedirs(os.path.dirname(output), exist_ok=True)
        with open(output, "w", encoding="utf-8") as f:
            f.write(text)
    except OSError:
        output = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "output", "entry.txt")
        os.makedirs(os.path.dirname(output), exist_ok=True)
        with open(output, "w", encoding="utf-8") as f:
            f.write(text)
        print("wrote %s (local fallback)" % output, file=sys.stderr)

    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
