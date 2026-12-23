#!/usr/bin/env python3
"""Write the Christmas bakery cat picture to /output/entry.png.

The picture was generated for this entry: an orange tabby in a chef's hat
and flour-dusted apron, caught mid-shift in a festive bakery at night,
one paw raised in a "shhh" while the ovens glow behind it. This program
ships that picture as an asset and copies it, byte for byte, to the path
the grader reads, after checking it fits the competition gate.
"""

import os
import struct
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


def asset_path():
    """Return the path of the bundled picture next to this file."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "assets", "entry.png")


def check_gate(data):
    """Raise ValueError unless data is a 1024x1024 PNG within the cap."""
    if len(data) > MAX_BYTES:
        raise ValueError(f"picture is {len(data)} bytes, over {MAX_BYTES}")
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("picture does not start with the PNG signature")
    # The IHDR chunk follows the signature: 4-byte length, "IHDR",
    # then width and height as big-endian 32-bit integers.
    if data[12:16] != b"IHDR":
        raise ValueError("first PNG chunk is not IHDR")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(f"picture is {width}x{height}, not 1024x1024")
    # A whole PNG ends with the empty IEND chunk: a zero length, the
    # "IEND" type, and its fixed CRC. Anything else means truncation.
    if data[-12:] != b"\x00\x00\x00\x00IEND\xaeB`\x82":
        raise ValueError("picture does not end with a complete IEND chunk")


def main():
    with open(asset_path(), "rb") as handle:
        data = handle.read()
    check_gate(data)
    os.makedirs("/output", exist_ok=True)
    # Write beside the target, then rename, so a reader never sees a
    # half-written picture if the run is cut short.
    staging = "/output/.entry.png.tmp"
    with open(staging, "wb") as handle:
        handle.write(data)
    os.replace(staging, "/output/entry.png")
    print(f"wrote /output/entry.png ({len(data)} bytes, 1024x1024)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
