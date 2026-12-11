#!/usr/bin/env python3
"""Restart Required to Update: The Honest One-Line Popup.

Writes one brutally honest restart popup line to <output>/entry.txt.
No network access, no arguments, no external files: the line is embedded
below so the program is fully self-contained.

The output directory defaults to /output and can be overridden with the
MAKEFUN_OUTPUT_DIR environment variable (handy for a local dry run).
Before writing, the line is validated against the competition gate
(1-199 characters, not only whitespace) so a bad line fails loudly
here instead of silently producing an invalid entry. The file is
written atomically: a temp file in the same directory is fsynced and
then renamed over the target, so a crash mid-write can never leave
a half-written entry.txt behind.
"""

import os
import sys
import tempfile

LINE = (
    "Restart required. Your 40 unsaved tabs, the half-written apology email, "
    "and the mystery tab playing jazz will all die in 10 minutes. "
    "We will not remember them. You will."
)

MIN_CHARS = 1
MAX_CHARS = 199


def output_dir() -> str:
    return os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def validate(line: str) -> None:
    if not line:
        sys.exit("error: entry line is empty")
    if len(line) < MIN_CHARS or len(line) > MAX_CHARS:
        sys.exit(
            f"error: entry line is {len(line)} characters, "
            f"must be {MIN_CHARS}-{MAX_CHARS}"
        )
    if not line.strip():
        sys.exit("error: entry line is only whitespace")
    line.encode("utf-8")  # raises on lone surrogates; the entry must be valid UTF-8


def write_entry(directory: str, line: str) -> str:
    os.makedirs(directory, exist_ok=True)
    target = os.path.join(directory, "entry.txt")
    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(line)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, target)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    return target


def main() -> None:
    validate(LINE)
    target = write_entry(output_dir(), LINE)
    data = LINE.encode("utf-8")
    print(f"wrote {target}: {len(LINE)} characters, {len(data)} bytes")


if __name__ == "__main__":
    main()
