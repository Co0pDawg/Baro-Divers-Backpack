"""Draw the Workshop preview image, docs/workshop/previews/base.png.

The original mod's preview is its backpack sprite alone on transparency. This scales
assets/backpackLK.png up with nearest-neighbour by the largest whole factor that fits a
512x512 canvas with a margin, and centres it there. Standard library only (zlib and
struct); it reads only 8-bit RGBA, non-interlaced PNGs, which the art is.

Usage: python -I tools/make_preview.py [--out FILE]
"""

from __future__ import annotations

import argparse
import struct
import zlib
from collections.abc import Sequence
from pathlib import Path

REPO_DIR = Path(__file__).resolve().parent.parent
ART_SOURCE = REPO_DIR / "assets" / "backpackLK.png"
PREVIEW = REPO_DIR / "docs" / "workshop" / "previews" / "base.png"
CANVAS = 512
MARGIN = 16  # transparent pixels kept clear on every side
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
RGBA = 4  # bytes per pixel


def chunks(data: bytes) -> list[tuple[bytes, bytes]]:
    """Split a PNG file into (type, payload) chunks.

    Raises:
        SystemExit: if the data is not a PNG.
    """
    if not data.startswith(PNG_SIGNATURE):
        raise SystemExit("not a PNG file")
    found: list[tuple[bytes, bytes]] = []
    pos = len(PNG_SIGNATURE)
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos : pos + 4])
        kind = data[pos + 4 : pos + 8]
        found.append((kind, data[pos + 8 : pos + 8 + length]))
        pos += 12 + length
    return found


def paeth(a: int, b: int, c: int) -> int:
    """Return the PNG Paeth predictor of left a, above b and upper-left c."""
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    return b if pb <= pc else c


def unfilter(raw: bytes, width: int, height: int) -> list[bytearray]:
    """Undo the per-row PNG filters and return each row's RGBA bytes.

    Raises:
        SystemExit: on an unknown filter type.
    """
    stride = width * RGBA
    rows: list[bytearray] = []
    prev = bytearray(stride)
    for y in range(height):
        start = y * (stride + 1)
        kind = raw[start]
        row = bytearray(raw[start + 1 : start + 1 + stride])
        for i in range(stride):
            left = row[i - RGBA] if i >= RGBA else 0
            up = prev[i]
            upper_left = prev[i - RGBA] if i >= RGBA else 0
            if kind == 0:
                predicted = 0
            elif kind == 1:
                predicted = left
            elif kind == 2:
                predicted = up
            elif kind == 3:
                predicted = (left + up) // 2
            elif kind == 4:
                predicted = paeth(left, up, upper_left)
            else:
                raise SystemExit(f"unknown PNG filter type {kind}")
            row[i] = (row[i] + predicted) & 0xFF
        rows.append(row)
        prev = row
    return rows


def read_rgba(path: Path) -> tuple[int, int, list[bytearray]]:
    """Return (width, height, rows of RGBA bytes) for an 8-bit RGBA PNG.

    Raises:
        SystemExit: if the PNG is not 8-bit RGBA without interlacing.
    """
    parts = chunks(path.read_bytes())
    header = next(payload for kind, payload in parts if kind == b"IHDR")
    width, height, depth, colour, _, _, interlace = struct.unpack(">IIBBBBB", header)
    if (depth, colour, interlace) != (8, 6, 0):
        raise SystemExit(f"{path}: expected 8-bit RGBA, not interlaced")
    raw = zlib.decompress(b"".join(p for kind, p in parts if kind == b"IDAT"))
    return width, height, unfilter(raw, width, height)


def scale_factor(width: int, height: int) -> int:
    """Return the largest whole factor that fits the canvas inside the margin.

    Raises:
        SystemExit: if the image does not fit even at its own size.
    """
    factor = (CANVAS - 2 * MARGIN) // max(width, height)
    if factor < 1:
        raise SystemExit(f"{width}x{height} does not fit {CANVAS}x{CANVAS}")
    return factor


def compose(width: int, height: int, rows: Sequence[bytearray]) -> list[bytearray]:
    """Scale the image up nearest-neighbour and centre it on a transparent canvas."""
    factor = scale_factor(width, height)
    left = (CANVAS - width * factor) // 2
    top = (CANVAS - height * factor) // 2
    canvas = [bytearray(CANVAS * RGBA) for _ in range(CANVAS)]
    for y, row in enumerate(rows):
        scaled = bytearray()
        for x in range(width):
            scaled += row[x * RGBA : (x + 1) * RGBA] * factor
        for dy in range(factor):
            start = left * RGBA
            canvas[top + y * factor + dy][start : start + len(scaled)] = scaled
    return canvas


def png_chunk(kind: bytes, payload: bytes) -> bytes:
    """Return one PNG chunk with its length and CRC."""
    crc = zlib.crc32(kind + payload)
    return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", crc)


def write_rgba(path: Path, rows: Sequence[bytearray]) -> None:
    """Write square RGBA rows as an 8-bit RGBA PNG, every row unfiltered."""
    size = len(rows)
    header = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    raw = b"".join(b"\x00" + bytes(row) for row in rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(
        PNG_SIGNATURE
        + png_chunk(b"IHDR", header)
        + png_chunk(b"IDAT", zlib.compress(raw, 9))
        + png_chunk(b"IEND", b"")
    )


def main(out: Path) -> None:
    """Draw the preview from the art and write it to out."""
    width, height, rows = read_rgba(ART_SOURCE)
    write_rgba(out, compose(width, height, rows))
    factor = scale_factor(width, height)
    print(f"Wrote {out}: {width}x{height} art at x{factor} on {CANVAS}x{CANVAS}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--out", type=Path, default=PREVIEW, help="output PNG")
    main(parser.parse_args().out)
