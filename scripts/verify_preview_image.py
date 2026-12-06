"""Print the label of an exact reviewed preview image, or 'unverified'."""

import hashlib
import sys


APPROVED = {
    "0fda656139cd58efdee64706acdbd09f05c7ff3702536faa2abaa98f8493b4f7": "assembled",
    "87ea5d21a153142fdc2eff82b2b00065193f60065eb1170c4664312b6fd44ef9": "gauges",
    "1deeeec2b9a4b5102b51715efbbf8b980982656414c2ad8947e5284ae5236911": "cleanup",
}
# The largest reviewed file is the assembled-computer screenshot.
MAX_IMAGE_BYTES = 221147


def identify(stream, approved=APPROVED):
    digest = hashlib.sha256()
    byte_count = 0
    try:
        while byte_count <= MAX_IMAGE_BYTES:
            data = stream.read(MAX_IMAGE_BYTES + 1 - byte_count)
            if data is None:
                return None
            if data == b"":
                return approved.get(digest.hexdigest()) if byte_count else None
            byte_count += len(data)
            digest.update(data)
    except (OSError, ValueError):
        return None
    return None


def read_input(args, stdin):
    binary = getattr(stdin, "buffer", None)
    if args or binary is None:
        return None
    try:
        if stdin.isatty():
            return None
    except (OSError, ValueError):
        return None
    return identify(getattr(binary, "raw", binary))


if __name__ == "__main__":
    label = read_input(sys.argv[1:], sys.stdin)
    print(label or "unverified")
    sys.exit(0 if label else 1)
