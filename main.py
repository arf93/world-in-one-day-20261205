#!/usr/bin/env python3
"""Entry point for make.fun news-image-20261205.

Writes the image to /output/entry.png (the kit's required output path)
or to entry.png next to this file when run locally.
Written fresh in the 5 Dec build session.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from generate import render  # noqa: E402

if __name__ == "__main__":
    out = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    render(out)
    print("wrote", out)