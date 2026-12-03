#!/usr/bin/env python3
"""Publish the one-emoji wallet entry to /output/entry.txt.

The make.fun gate for this bounty accepts UTF-8 text of 1 to 280
characters, not only whitespace. The entry itself must be exactly one
single emoji and nothing else: one drop-of-blood emoji (U+1FA78)
showing a wallet bleeding out today.

This program reads the emoji from the entry.txt beside it, checks it
against that gate, writes it to /output/entry.txt and reads the file
back to confirm the bytes on disk are exactly the emoji that was
checked.
"""

import sys
from pathlib import Path

EXPECTED = "\U0001FA78"  # 🩸 DROP OF BLOOD: the wallet is bleeding.
SOURCE = Path(__file__).with_name("entry.txt")
OUTPUT = Path("/output/entry.txt")
FALLBACK = Path(__file__).with_name("output") / "entry.txt"


def load_emoji() -> str:
    """Return the entry, requiring the file to hold exactly it.

    The file may end with one trailing newline and nothing else: no
    leading blank lines, no padding, no second emoji, no words. A
    looser read that strips whitespace would silently pass a file
    whose bytes differ from the emoji that was checked, so the shape
    is enforced here.
    """
    raw = SOURCE.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(f"entry.txt is not valid UTF-8: {exc}") from exc
    if text.endswith("\n"):
        text = text[:-1]
    if text != text.strip() or "\n" in text or "\r" in text:
        raise ValueError(
            "entry.txt must hold exactly one emoji "
            "(one optional trailing newline, nothing else)"
        )
    return text


def check(emoji: str) -> None:
    problems = []
    if len(emoji) != 1:
        problems.append(f"entry is {len(emoji)} characters, must be exactly 1")
    if emoji != EXPECTED:
        problems.append("entry is not the drop-of-blood emoji")
    if len(emoji.encode("utf-8")) != 4:
        # Ties go to the smaller text: a VS16 or ZWJ variant of the same
        # look would cost bytes and lose tie-breaks, so refuse it here.
        problems.append("entry is not 4 bytes, the smallest form of this emoji")
    if not emoji.strip():
        problems.append("entry is empty or whitespace only")
    if problems:
        raise ValueError("; ".join(problems))


def publish(emoji: str) -> Path:
    data = emoji.encode("utf-8")
    for target in (OUTPUT, FALLBACK):
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            return target
        except OSError:
            continue
    raise OSError("no writable output path")


def main() -> int:
    try:
        emoji = load_emoji()
        check(emoji)
        written = publish(emoji)
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if written.read_bytes() != emoji.encode("utf-8"):
        print("error: readback does not match the checked entry", file=sys.stderr)
        return 1
    print(emoji)
    print(
        f"(1 character, {len(emoji.encode('utf-8'))} bytes, "
        f"written to {written})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
