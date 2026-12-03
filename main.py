#!/usr/bin/env python3
"""The One Percent Excuse - entry runner.

Loads the one-line entry from the entry.txt sitting next to this
file, enforces the house gate (1-200 characters, exactly one line,
not blank), publishes the entry to /output/entry.txt and echoes it
to stdout. Python 3 standard library only, no network.
"""

import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENTRY_PATH = HERE / "entry.txt"
PRIMARY_OUTPUT = Path("/output/entry.txt")
FALLBACK_OUTPUT = HERE / "output" / "entry.txt"
MIN_CHARS = 1
MAX_CHARS = 200


class GateError(Exception):
    """The entry broke the house gate; the message says how."""


@dataclass(frozen=True)
class Entry:
    """A validated entry: the exact text the judges will read."""

    text: str

    @property
    def char_count(self) -> int:
        return len(self.text)

    @property
    def payload(self) -> bytes:
        return self.text.encode("utf-8")


def check(text: str) -> str:
    """Return the canonical entry text or raise GateError.

    Every gate rule is checked and all problems are reported at
    once, so a bad entry fails with the full list instead of
    whichever rule happened to trip first.
    """
    candidate = text.strip()
    problems = []
    if not candidate:
        problems.append("entry is empty or all whitespace")
    if "\n" in candidate or "\r" in candidate:
        problems.append("entry must be a single line")
    if not MIN_CHARS <= len(candidate) <= MAX_CHARS:
        problems.append(
            "entry is %d chars, gate is %d-%d"
            % (len(candidate), MIN_CHARS, MAX_CHARS)
        )
    # File-shape check: strip() alone would silently forgive a file
    # padded with blank lines or stray spaces, and then the text on
    # disk would not be the text that was validated. The file must
    # hold exactly the entry, optionally with one trailing newline.
    if text not in (candidate, candidate + "\n"):
        problems.append("entry file has stray surrounding whitespace")
    if problems:
        raise GateError("; ".join(problems))
    return candidate


def load_entry(path: Path = ENTRY_PATH) -> Entry:
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise GateError("cannot read %s: %s" % (path, exc)) from exc
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise GateError("entry is not valid UTF-8: %s" % exc) from exc
    return Entry(text=check(text))


def publish(entry: Entry) -> Path:
    """Write the entry bytes to the output file and verify them.

    The primary target is /output/entry.txt; if that path is not
    writable (local dry runs outside the grading box), fall back to
    an output/ folder beside this file. The written bytes are read
    back and compared, so a newline or encoding slip fails here
    instead of at grading time.
    """
    last_error = None
    for target in (PRIMARY_OUTPUT, FALLBACK_OUTPUT):
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(entry.payload)
        except OSError as exc:
            last_error = exc
            continue
        if target.read_bytes() != entry.payload:
            raise GateError("round-trip mismatch on %s" % target)
        return target
    raise GateError("could not write the output file: %s" % last_error)


def main() -> int:
    try:
        entry = load_entry()
        target = publish(entry)
    except GateError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1
    if target != PRIMARY_OUTPUT:
        print("wrote %s (local fallback)" % target, file=sys.stderr)
    print("%s (%d chars)" % (entry.text, entry.char_count))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
