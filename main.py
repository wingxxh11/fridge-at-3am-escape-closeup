#!/usr/bin/env python3
"""Entrypoint: write the fridge-at-3-a.m. image to /output/entry.png.

The image is drawn by fridge_art.py (PIL shapes, 2x supersampled) and
shipped as entry.png in this repository. The pinned server image does
not provide PIL, so this program is a deterministic stdlib-only copier:
it copies the shipped entry.png to the output directory and verifies the
copy with the standard library only — PNG signature, IHDR dimensions,
and a byte-for-byte hash comparison against the source. Both runs of
the harness write identical bytes.
"""
import hashlib
import os
import shutil
import struct
from pathlib import Path

EXPECTED_SIZE = (1024, 1024)
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def png_dimensions(path):
    """Return (width, height) parsed from the PNG IHDR chunk."""
    with open(path, "rb") as fh:
        header = fh.read(24)
    if len(header) < 24 or header[:8] != PNG_SIGNATURE or header[12:16] != b"IHDR":
        raise RuntimeError(f"{path} is not a valid PNG (bad signature or missing IHDR)")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_output(source, output):
    """Fail loudly unless the copy is a byte-identical 1024x1024 PNG."""
    size = png_dimensions(output)
    if size != EXPECTED_SIZE:
        raise RuntimeError(
            f"expected {EXPECTED_SIZE[0]}x{EXPECTED_SIZE[1]} PNG, got {size[0]}x{size[1]}"
        )
    if sha256(output) != sha256(source):
        raise RuntimeError("output differs from the shipped entry.png")


def main():
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.png"
    shutil.copyfile(source, out_path)
    os.chmod(out_path, 0o644)
    verify_output(source, out_path)


if __name__ == "__main__":
    main()
