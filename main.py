#!/usr/bin/env python3
"""Write a one-line Yelp review from a pack of instant noodles."""

import os
import tempfile
from pathlib import Path

ENTRY = (
    "★☆☆☆☆ Third packet this week, boiled at 2am in yesterday's unwashed "
    "mug, assignment due at nine still blank — I'm the only thing in this "
    "kitchen that got finished tonight."
)
MAX_CHARS = 199


def validate(text: str) -> str:
    if not text.strip():
        raise ValueError("entry must not be blank")
    if text != text.strip():
        raise ValueError("entry must not have leading or trailing whitespace")
    if any(ord(char) < 32 or ord(char) == 127 for char in text):
        raise ValueError("entry must be a single line without control characters")
    stars = text.split(maxsplit=1)[0]
    if len(stars) != 5 or set(stars) - {"★", "☆"} or "★" not in stars:
        raise ValueError("entry must open with a five-star Yelp rating")
    if len(text) > MAX_CHARS:
        raise ValueError(f"entry is {len(text)} characters; limit is {MAX_CHARS}")
    text.encode("utf-8")
    return text


def output_dir() -> Path:
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if configured:
        return Path(configured)
    default = Path("/output")
    try:
        default.mkdir(parents=True, exist_ok=True)
        probe = default / ".write-probe"
        probe.write_text("", encoding="utf-8")
        probe.unlink()
        return default
    except OSError:
        return Path("./output")


def main() -> None:
    text = validate(ENTRY)
    directory = output_dir()
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / "entry.txt"
    fd, tmp_name = tempfile.mkstemp(dir=directory, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
        os.replace(tmp_name, target)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
    if target.read_text(encoding="utf-8") != text:
        raise RuntimeError("read-back verification failed")


if __name__ == "__main__":
    main()
