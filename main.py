#!/usr/bin/env python3
"""Restart Required to Update: The Honest One-Line Popup.

Writes one brutally honest restart popup line to /output/entry.txt.
No network access, no arguments, no external files: the line is embedded
below so the program is fully self-contained.
"""

import os

LINE = (
    "Restart required. Your 40 unsaved tabs, the half-written apology email, "
    "and the mystery tab playing jazz will all die in 10 minutes. "
    "We will not remember them. You will."
)


def main() -> None:
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as f:
        f.write(LINE)


if __name__ == "__main__":
    main()
