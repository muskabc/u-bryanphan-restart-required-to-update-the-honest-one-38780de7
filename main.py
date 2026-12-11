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

Permissions matter because the grader reads the output as a different
user: the output directory is left world-readable and enterable (0755)
and the finished entry.txt is left world-readable (0644). A temp file
starts out private (0600), so its mode is opened up before the rename;
renaming alone would carry the private mode over to the final file.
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

DIR_MODE = 0o755
FILE_MODE = 0o644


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


def prepare_dir(directory: str) -> None:
    os.makedirs(directory, mode=DIR_MODE, exist_ok=True)
    # makedirs leaves an already-existing directory's mode alone, and the
    # grader reads as another user, so enforce the mode explicitly.
    os.chmod(directory, DIR_MODE)


def write_entry(directory: str, line: str) -> str:
    prepare_dir(directory)
    target = os.path.join(directory, "entry.txt")
    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(line)
            f.flush()
            os.fsync(f.fileno())
        # mkstemp creates the temp file 0600; open it up before the rename,
        # otherwise the private mode follows the file to its final name.
        os.chmod(tmp_path, FILE_MODE)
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
