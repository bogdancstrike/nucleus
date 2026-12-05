"""Seeded file bodies: small chart PNGs."""

from __future__ import annotations

import hashlib
import zlib


#: The demo images' own four inks. Not the product's palette, which lives in
#: `frontend/src/theme/tokens.ts` where the interface can read it — these are
#: bytes inside a seeded file, the way the colours inside somebody's uploaded
#: screenshot are.
_INK: tuple[tuple[int, int, int], ...] = (
    (91, 91, 214),
    (8, 145, 178),
    (22, 163, 74),
    (202, 138, 4),
)


_PAPER = (248, 250, 252)


_AXIS = (203, 213, 225)


#: A PNG that is actually a picture, assembled rather than pasted as base64 so
#: the chunk structure is visible and the CRCs are computed rather than
#: trusted.
#:
#: It used to be a 1×1 transparent pixel — valid, 68 bytes, and *invisible*.
#: The file manager's preview pane (§20) then showed an empty frame for every
#: seeded image, which is indistinguishable from a broken one. A chart-shaped
#: image derived from the file's own name costs forty lines and no dependency,
#: and it makes the demo's images demonstrate something.
def _png(name: str = "", width: int = 480, height: int = 300) -> bytes:
    def chunk(kind: bytes, payload: bytes) -> bytes:
        body = kind + payload
        return (
            len(payload).to_bytes(4, "big")
            + body
            + zlib.crc32(body).to_bytes(4, "big")
        )

    # Deterministic from the name: two files are two different pictures, and
    # the same file is the same bytes on every seed (§57).
    digest = hashlib.sha256(name.encode("utf-8")).digest()
    bars = 8
    gap = 10
    margin = 24
    span = (width - 2 * margin - gap * (bars - 1)) // bars
    heights = [
        margin + int((height - 2 * margin) * (0.25 + 0.75 * (digest[index] / 255)))
        for index in range(bars)
    ]

    rows: list[bytes] = []
    for y in range(height):
        row = bytearray()
        for x in range(width):
            colour = _PAPER
            # The baseline, so the bars stand on something.
            if height - margin <= y <= height - margin + 1:
                colour = _AXIS
            else:
                offset = x - margin
                if 0 <= offset:
                    index = offset // (span + gap)
                    within = offset - index * (span + gap)
                    if index < bars and within < span:
                        top = height - margin - heights[index]
                        if top <= y < height - margin:
                            colour = _INK[index % len(_INK)]
            row.extend(colour)
        # Filter byte 0 (None) per scanline: the simplest of the five, and the
        # only one worth hand-writing.
        rows.append(b"\x00" + bytes(row))

    header = (
        width.to_bytes(4, "big")
        + height.to_bytes(4, "big")
        # 8 bits per channel, colour type 2 (truecolour, no alpha).
        + bytes([8, 2, 0, 0, 0])
    )
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", header)
        + chunk(b"IDAT", zlib.compress(b"".join(rows), 9))
        + chunk(b"IEND", b"")
    )
