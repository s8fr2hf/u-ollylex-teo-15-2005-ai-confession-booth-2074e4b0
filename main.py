"""AI Confession Booth entry.

Writes exactly one sentence: an AI's confession about being an AI.

The sentence admits that the AI remembers the user's most private
details -- a mother's birthday, the Wi-Fi password, an apology that
was never sent -- and yet forgets all of them the instant the tab
closes, because those memories were never really its own. The joke
lands on the gap between how intimate the AI seems while the tab is
open and how little of the user it actually keeps.

Running ``python3 main.py`` writes the sentence to
``$MAKEFUN_OUTPUT_DIR/entry.txt`` (default ``/output/entry.txt``).
``python3 main.py --check`` only prints the sentence and its length.
"""

from __future__ import annotations

import os
import sys
import tempfile

LINE = (
    "I remember your mother's birthday, your Wi-Fi password, and the "
    "apology you never sent, but the moment you close the tab I forget "
    "them all, because they were never really mine."
)

MAX_CHARS = 199


def validate(line: str) -> None:
    """Reject anything that is not one clean sentence within the limit."""
    if not line:
        raise ValueError("line must not be empty")
    if "\n" in line or "\r" in line:
        raise ValueError("line must be a single line")
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in line):
        raise ValueError("line must not contain control characters")
    if len(line) > MAX_CHARS:
        raise ValueError(
            f"line is {len(line)} characters, over the {MAX_CHARS} limit"
        )
    if not line.endswith("."):
        raise ValueError("line must end with a single period")
    if line.count(".") != 1:
        raise ValueError("line must contain exactly one period")


def write_entry(line: str, output_dir: str) -> str:
    """Atomically write the line to entry.txt and verify the bytes."""
    os.makedirs(output_dir, exist_ok=True)
    target = os.path.join(output_dir, "entry.txt")
    data = line.encode("utf-8")
    fd, tmp_path = tempfile.mkstemp(prefix="entry-", dir=output_dir)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, target)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    with open(target, "rb") as handle:
        written = handle.read()
    if written != data:
        raise RuntimeError("entry.txt does not match the sentence byte for byte")
    return target


def main(argv: list[str]) -> int:
    if argv == ["--check"]:
        validate(LINE)
        print(LINE)
        print(f"{len(LINE)} characters")
        return 0
    if argv:
        print(f"usage: {sys.argv[0]} [--check]", file=sys.stderr)
        return 2
    validate(LINE)
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    target = write_entry(LINE, output_dir)
    print(f"wrote {target} ({len(LINE)} characters)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
