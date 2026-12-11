#!/usr/bin/env python3
"""Emit the bundled fridge-at-3-a.m. image as /output/entry.png.

Deterministic and offline: validate the image shipped beside this
script, copy it byte-for-byte, set mode 0644, then verify the copy by
size and SHA-256 before reporting success.
"""

import hashlib
import os
import shutil
import stat
import sys

MAX_BYTES = 1024 * 1024  # gate limit: at most 1 MiB
OUTPUT_DIR = "/output"
OUTPUT_NAME = "entry.png"
JPEG_MAGIC = b"\xff\xd8\xff"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, OUTPUT_NAME)
    try:
        info = os.stat(source)
    except OSError as exc:
        print(f"cannot stat bundled image {source}: {exc}", file=sys.stderr)
        return 1
    if not stat.S_ISREG(info.st_mode):
        print(f"bundled image is not a regular file: {source}", file=sys.stderr)
        return 1
    size = info.st_size
    if size == 0 or size > MAX_BYTES:
        print(f"image size out of range: {size} bytes (max {MAX_BYTES})",
              file=sys.stderr)
        return 1
    with open(source, "rb") as f:
        head = f.read(8)
    if not (head.startswith(JPEG_MAGIC) or head.startswith(PNG_MAGIC)):
        print("bundled image is not JPEG or PNG", file=sys.stderr)
        return 1
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    dest = os.path.join(OUTPUT_DIR, OUTPUT_NAME)
    shutil.copyfile(source, dest)
    os.chmod(dest, 0o644)
    if os.path.getsize(dest) != size:
        print("copy verification failed: size mismatch", file=sys.stderr)
        return 1
    if digest(dest) != digest(source):
        print("copy verification failed: hash mismatch", file=sys.stderr)
        return 1
    print(f"wrote {dest} ({size} bytes, sha256 {digest(dest)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
