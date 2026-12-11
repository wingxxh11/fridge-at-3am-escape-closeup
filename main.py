#!/usr/bin/env python3
"""Entrypoint: render the fridge-at-3-a.m. image to /output/entry.png."""
import hashlib
import os
import struct
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fridge_art import render

EXPECTED_SIZE = (1024, 1024)
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def _png_dimensions(path):
    """Return (width, height) parsed from the PNG IHDR chunk."""
    with open(path, "rb") as fh:
        header = fh.read(24)
    if len(header) < 24 or header[:8] != PNG_SIGNATURE or header[12:16] != b"IHDR":
        raise RuntimeError(f"{path} is not a valid PNG (bad signature or missing IHDR)")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def _sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_output(path):
    """Fail loudly unless the output is a deterministic 1024x1024 PNG.

    Renders a second copy to a temporary file and compares bytes, so a
    nondeterministic render (which would leave the entry unranked) is
    caught here instead of silently shipping.
    """
    size = _png_dimensions(path)
    if size != EXPECTED_SIZE:
        raise RuntimeError(f"expected {EXPECTED_SIZE[0]}x{EXPECTED_SIZE[1]} PNG, got {size[0]}x{size[1]}")
    fd, probe_path = tempfile.mkstemp(suffix=".png", prefix="fridge-determinism-")
    os.close(fd)
    try:
        render(probe_path)
        if _png_dimensions(probe_path) != EXPECTED_SIZE:
            raise RuntimeError("determinism probe rendered at the wrong size")
        if _sha256(probe_path) != _sha256(path):
            raise RuntimeError("render is nondeterministic: two renders differ")
    finally:
        if os.path.exists(probe_path):
            os.remove(probe_path)


def main():
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    render(out_path)
    verify_output(out_path)


if __name__ == "__main__":
    main()
