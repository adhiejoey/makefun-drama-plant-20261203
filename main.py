# Drama queen houseplant: copy the entry line to the output dir.
#
# The line itself lives in entry.txt, next to this script. Before
# anything is written, the line has to clear the bounty gate:
#   * it decodes as UTF-8
#   * it is a single line, 1 to 140 characters
#   * it has no whitespace hanging off either end
# The output is the same bytes, written to
# $MAKEFUN_OUTPUT_DIR/entry.txt (or /output by default).
# This script uses only the standard library.

import os
import sys

LIMIT = 140
ENTRY_FILE = "entry.txt"


def main():
    def die(message):
        sys.stderr.write("error: " + message + "\n")
        return 1

    home = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(home, ENTRY_FILE)

    if not os.path.isfile(source):
        return die("entry.txt is missing next to main.py")
    try:
        with open(source, "rb") as handle:
            blob = handle.read()
    except OSError as exc:
        return die("cannot read entry.txt: %s" % exc)

    try:
        line = blob.decode("utf-8")
    except UnicodeDecodeError as exc:
        return die("entry.txt is not valid UTF-8: %s" % exc)

    if line.startswith("\ufeff"):
        return die("entry starts with a UTF-8 byte-order mark")
    if len(line) == 0:
        return die("entry is empty")
    if len(line) > LIMIT:
        return die(
            "entry is %d characters; the limit is %d" % (len(line), LIMIT)
        )
    if line.strip() == "":
        return die("entry is only whitespace")
    if "\n" in line or "\r" in line:
        return die("entry must be a single line")
    if line.strip() != line:
        return die("entry must not start or end with whitespace")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        return die("cannot create output dir %s: %s" % (out_dir, exc))
    target = os.path.join(out_dir, ENTRY_FILE)
    try:
        with open(target, "wb") as handle:
            handle.write(blob)
    except OSError as exc:
        return die("cannot write %s: %s" % (target, exc))
    with open(target, "rb") as handle:
        if handle.read() != blob:
            return die("output does not match entry.txt")

    sys.stdout.write(
        "wrote %d-character entry to %s\n" % (len(line), target)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
