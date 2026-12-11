#!/usr/bin/env python3
"""Entrypoint: render the fridge-at-3-a.m. image to /output/entry.png."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fridge_art import render


def main():
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    render(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
