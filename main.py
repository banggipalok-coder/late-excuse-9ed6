#!/usr/bin/env python3
"""One Line: The Funniest Excuse for Being Late.

Writes a single deadpan excuse line to entry.txt in the output
directory and verifies it round-trips exactly.
"""

import os
import re
import sys
from pathlib import Path

# V2 sharpened after the V1 run: V1 passed mechanically at 98 chars but
# never stated when the "meeting" ended, so the lateness stayed vague.
# V2 adds the 07:38 adjournment (98 minutes after the 06:00 alarms) and
# swaps the soft "let me sleep" for the more absurd "snooze me" vote.
LINE = "I set 3 alarms for 06:00, they ran a 42-minute standup without me, voted 2-1 to snooze me, and adjourned at 07:38."

REQUIRED_MARKERS = ("alarms", "standup", "voted", "adjourned")
TIME_PATTERN = re.compile(r"\b\d{2}:\d{2}\b")
NUMBER_GROUP = re.compile(r"\d+")


def validate(line):
    """Check the line against the bounty judge criteria.

    Judge rules encoded here: exactly one line, one joke readable in
    two seconds (tightened to 140 chars, under the 199 hard limit),
    plain ASCII, one deadpan sentence, and specific quantitative
    detail (at least 3 number groups and 2 clock times) instead of
    a generic excuse.
    """
    errors = []
    if "\n" in line or "\r" in line:
        errors.append("line must be a single line with no newline characters")
    if line != line.strip():
        errors.append("line must not have leading or trailing whitespace")
    if "  " in line:
        errors.append("line must not contain double spaces")
    if not line:
        errors.append("line must not be empty")
    if len(line) > 199:
        errors.append(f"line is {len(line)} chars, hard limit is 199")
    if len(line) > 140:
        errors.append(f"line is {len(line)} chars, two-second limit is 140")
    try:
        line.encode("ascii")
    except UnicodeEncodeError:
        errors.append("line must be plain ASCII")
    if len(NUMBER_GROUP.findall(line)) < 3:
        errors.append("line must contain at least 3 quantitative number groups")
    if len(TIME_PATTERN.findall(line)) < 2:
        errors.append("line must contain at least 2 clock times (HH:MM)")
    for marker in REQUIRED_MARKERS:
        if marker not in line:
            errors.append(f"line is missing required marker: {marker}")
    if not line.endswith("."):
        errors.append("line must end with a single deadpan period")
    if line.count(".") != 1:
        errors.append("line must be exactly one sentence (one period)")
    if not line[0].isupper():
        errors.append("line must start with a capital letter")
    return errors


def output_path():
    """Return the entry.txt path: env override, /output, else local."""
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        return Path(env_dir) / "entry.txt"
    system_output = Path("/output")
    try:
        if system_output.is_dir() and os.access(system_output, os.W_OK):
            return system_output / "entry.txt"
    except OSError:
        pass
    return Path(__file__).resolve().parent / "output" / "entry.txt"


def main():
    errors = validate(LINE)
    if errors:
        for err in errors:
            print(f"VALIDATION FAILED: {err}", file=sys.stderr)
        return 1

    target = output_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(LINE + "\n", encoding="ascii")

    written = target.read_text(encoding="ascii")
    if written != LINE + "\n":
        print("ROUND-TRIP FAILED: written content does not match LINE", file=sys.stderr)
        return 1

    committed = Path(__file__).resolve().parent / "entry.txt"
    if committed.is_file():
        if committed.read_text(encoding="ascii") != LINE + "\n":
            print("COMMITTED FILE MISMATCH: entry.txt differs from LINE", file=sys.stderr)
            return 1

    print(LINE)
    print(f"OK: {len(LINE)} chars, written to {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
