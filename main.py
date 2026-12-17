#!/usr/bin/env python3
"""Two Hours Late, One Perfect Excuse — make.fun bounty entry.

Writes the exact entry text to /output/entry.txt (UTF-8, single
trailing newline, mode 0644), creating /output if needed.
Gate: 1-180 characters, at most 25 words.

Revision: switched to pathlib, added a read-back self-check so a
truncated or mangled write fails loudly instead of passing silently,
and made validation return a small report used by the CLI output.
"""

import sys
from pathlib import Path

ENTRY = (
    "Boss, my mattress filed a motion to extend recess, and I lost. "
    "I'll be two hours late but fully awake for the appeal."
)
OUTPUT_PATH = Path("/output/entry.txt")
MIN_CHARS = 1
MAX_CHARS = 180
MAX_WORDS = 25
FILE_MODE = 0o644


def validate(text: str) -> tuple[int, int]:
    """Enforce the bounty gate; return (char_count, word_count)."""
    char_count = len(text)
    word_count = len(text.split())
    if not MIN_CHARS <= char_count <= MAX_CHARS:
        raise ValueError(
            f"entry must be {MIN_CHARS}-{MAX_CHARS} characters, got {char_count}"
        )
    if word_count > MAX_WORDS:
        raise ValueError(
            f"entry must be at most {MAX_WORDS} words, got {word_count}"
        )
    if text != text.strip() or "\n" in text or "\r" in text:
        raise ValueError("entry must be one trimmed line with no newline")
    return char_count, word_count


def write_entry(path: Path = OUTPUT_PATH) -> tuple[int, int]:
    char_count, word_count = validate(ENTRY)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = (ENTRY + "\n").encode("utf-8")
    path.write_bytes(payload)
    path.chmod(FILE_MODE)
    # Read-back check: bytes on disk must match exactly.
    if path.read_bytes() != payload:
        raise RuntimeError(f"read-back mismatch for {path}")
    return char_count, word_count


def main() -> int:
    try:
        char_count, word_count = write_entry()
    except (ValueError, RuntimeError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"wrote {OUTPUT_PATH}: {char_count} chars, {word_count} words")
    return 0


if __name__ == "__main__":
    sys.exit(main())
