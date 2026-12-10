"""Leave all three subtitle languages available for manual selection."""

from pathlib import Path
from struct import unpack_from


def manual_subtitles(filename):
    # The MOV muxer enables the first text track even with -disposition:s 0.
    # Clear only the track_enabled bit, preserving the other track flags.
    path = Path(filename)
    data = bytearray(path.read_bytes())

    def boxes(lo, hi):
        while lo < hi:
            size, kind = unpack_from(">I4s", data, lo)
            if size < 8 or lo + size > hi:
                raise ValueError("Unexpected box layout")
            yield kind, lo + 8, lo + size
            lo += size

    def child(lo, hi, kind):
        return next((a, b) for k, a, b in boxes(lo, hi) if k == kind)

    count = 0
    for k, start, end in boxes(*child(0, len(data), b"moov")):
        if k != b"trak":
            continue
        meta = child(start, end, b"mdia")
        offset, _ = child(*meta, b"hdlr")
        if data[offset + 8 : offset + 12] in (b"sbtl", b"text", b"subt"):
            header, _ = child(start, end, b"tkhd")
            data[header + 3] &= 0xFE
            count += 1
    if count != 3:
        raise ValueError("Expected three subtitle tracks")
    path.write_bytes(data)
