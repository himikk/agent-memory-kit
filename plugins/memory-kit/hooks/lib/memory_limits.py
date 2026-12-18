"""One interpretation of MEMORY.md and the CMK limits for both hooks."""
import os
from pathlib import Path
import sys


def positive_env(name, default):
    try:
        value = int(os.environ.get(name, default))
        return value if value > 0 else default
    except ValueError:
        return default


LINE_CAP = positive_env("CMK_MEMORY_LINE_CAP", 180)
BYTE_CAP = positive_env("CMK_MEMORY_BYTE_CAP", 32768)
MAXLINE_CAP = positive_env("CMK_MEMORY_MAXLINE_CAP", 3000)
CAPS = f"{LINE_CAP} lines / {BYTE_CAP} bytes / {MAXLINE_CAP} chars per line"


def read_cache(path):
    # Preserve CRLF bytes. Both hooks count an unterminated final line.
    if path.parent.is_symlink() or path.is_symlink() or not path.is_file():
        raise OSError("Expected a regular project cache")
    return path.read_bytes().decode("utf-8")


def measure(content):
    lines = content.splitlines()
    return len(lines), len(content.encode("utf-8")), max(map(len, lines), default=0)


def breaches(content):
    lines, size, longest = measure(content)
    return [
        f"{label} = {value} (cap {limit})"
        for label, value, limit in (
            ("lines", lines, LINE_CAP),
            ("bytes", size, BYTE_CAP),
            ("longest line", longest, MAXLINE_CAP),
        )
        if value > limit
    ]


if __name__ == "__main__":
    path = Path(sys.argv[1])
    try:
        text = read_cache(path)
        # Tab-separated fields contain only labels and numbers, never cache content.
        print(measure(text)[0], int(path.stat().st_mtime), CAPS, ", ".join(breaches(text)), sep="\t")
    except (OSError, UnicodeError):
        print(0, 0, CAPS, "", sep="\t")
