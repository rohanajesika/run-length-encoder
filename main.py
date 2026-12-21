"""Fastest run-length encoder for the make.fun bounty.

Reads the single input file in $MAKEFUN_INPUT_DIR (default /input),
encodes its one line of lowercase letters as letter+count per maximal
run (aaabbc -> a3b2c1), and writes the answer to the matching .out
file in $MAKEFUN_OUTPUT_DIR (default /output).

Strategy, chosen by sampling 16 windows spread over the input:
- every sampled window has no equal neighbours: the whole line may be
  all single-letter runs, verified in bulk with a big-integer xor;
  the answer is then the line interleaved with '1's, built with
  slice assignment;
- every sampled window is one letter: the whole line may be a single
  run, verified with bytes.count;
- some sampled window holds a run of 33+ letters: scan in 256-byte
  chunks, skipping homogeneous chunks whole instead of iterating
  every letter of a long run;
- otherwise: one tight loop over the letters, emitting each finished
  run from a prebuilt letter+count table (counts past the table fall
  back to str(count)).
"""

import os

# COMBO[letter][count] for counts 0..18, indexed by the letter's byte
# value; rows outside a-z are never used. Longer runs are rare enough
# that building a bigger table each start would cost more than the
# str(count) fallback they would save.
COMBO = [None] * 97 + [
    [chr(c) + str(n) for n in range(19)] for c in range(97, 123)
] + [None] * 133

# Maps a byte to 0 if it is zero, else 1 (for transition markers).
TO01 = bytes([0] + [1] * 255)


def plain(d):
    """Encode by iterating every letter once."""
    parts = []
    append = parts.append
    combo = COMBO
    prev = d[0]
    n = 1
    for c in d[1:]:
        if c != prev:
            try:
                append(combo[prev][n])
            except IndexError:
                append(chr(prev) + str(n))
            prev = c
            n = 1
        else:
            n += 1
    try:
        append(combo[prev][n])
    except IndexError:
        append(chr(prev) + str(n))
    return "".join(parts).encode()


def chunked(d):
    """Encode skipping homogeneous 256-byte chunks whole.

    Wins when long runs hold a large share of the letters: the inner
    loop then only walks the mixed chunks.
    """
    patterns = [bytes((c,)) * 256 for c in range(256)]
    parts = []
    append = parts.append
    combo = COMBO
    prev = -1
    n = 0
    for i in range(0, len(d), 256):
        chunk = d[i:i + 256]
        if len(chunk) == 256 and chunk == patterns[chunk[0]]:
            if chunk[0] == prev:
                n += 256
            else:
                if n:
                    try:
                        append(combo[prev][n])
                    except IndexError:
                        append(chr(prev) + str(n))
                prev = chunk[0]
                n = 256
        else:
            for c in chunk:
                if c != prev:
                    if n:
                        try:
                            append(combo[prev][n])
                        except IndexError:
                            append(chr(prev) + str(n))
                    prev = c
                    n = 1
                else:
                    n += 1
    if n:
        try:
            append(combo[prev][n])
        except IndexError:
            append(chr(prev) + str(n))
    return "".join(parts).encode()


def encode(d):
    """Encode one line of lowercase letters (bytes, no line end)."""
    total = len(d)
    if total < 8192:
        return plain(d) if total else b""

    # Sample 16 windows spread over the line. In each window the
    # transition marker has a 1 at every run start: marker byte i is
    # 1 exactly where the letter changes. The xor of the window as a
    # little-endian integer with itself shifted by one byte is zero
    # in byte i exactly where letters i and i+1 are equal.
    ones = 0
    sampled = 0
    single = True
    long_run = False
    for k in range(16):
        off = k * total // 16
        window = d[off:off + 1024]
        size = len(window)
        x = int.from_bytes(window, "little")
        diff = (x ^ (x >> 8)).to_bytes(size, "little")
        marker = b"\x01" + diff[:-1].translate(TO01)
        starts = marker.count(1)
        ones += starts
        sampled += size
        if starts != 1:
            single = False
        if b"\x00" * 32 in marker:
            long_run = True

    if ones == sampled:
        # No equal neighbours in any window: verify the whole line
        # the same way, then interleave the letters with '1's.
        x = int.from_bytes(d, "little")
        diff = (x ^ (x >> 8)).to_bytes(total, "little")
        if diff.count(0) == 0:
            out = bytearray(2 * total)
            out[0::2] = d
            out[1::2] = b"1" * total
            return bytes(out)
        return plain(d)
    if single and d.count(d[:1]) == total:
        return d[:1] + str(total).encode()
    if long_run:
        return chunked(d)
    return plain(d)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    # Strip whatever line end is present (LF, CR LF, or none); the
    # letters themselves are a-z, so this can only remove the ending.
    data = data.rstrip(b"\r\n")
    stem = name[:-3] if name.endswith(".in") else name
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, stem + ".out"), "wb") as f:
        f.write(encode(data) if data else b"")


main()
