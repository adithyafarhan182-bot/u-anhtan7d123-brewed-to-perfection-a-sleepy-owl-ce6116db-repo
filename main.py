"""Brewed to Perfection: a sleepy owl barista's first crooked-heart latte.

The illustration ships in this repository as entry.png (1024x1024), so
this program needs nothing beyond the Python standard library: it copies
that bundled PNG to the grader's output directory as entry.png.  This
keeps the entry runnable in a stdlib-only grading environment.
"""

import os
import shutil
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def bundled_png():
    """Return the path of the entry.png that sits next to this script."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "entry.png")


def output_dir():
    """Grader-provided output directory, falling back to /output."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def main():
    source = bundled_png()
    if not os.path.isfile(source):
        sys.exit("bundled entry.png not found next to main.py: " + source)

    with open(source, "rb") as handle:
        header = handle.read(len(PNG_SIGNATURE))
    if header != PNG_SIGNATURE:
        sys.exit("bundled entry.png is not a valid PNG file")

    destination_dir = output_dir()
    os.makedirs(destination_dir, exist_ok=True)
    destination = os.path.join(destination_dir, "entry.png")

    # Copy byte-for-byte so the graded image is exactly the bundled one;
    # skip the copy only when source and destination are the same file.
    if os.path.abspath(source) != os.path.abspath(destination):
        shutil.copyfile(source, destination)


if __name__ == "__main__":
    main()
