import os
import sys

sys.set_int_max_str_digits(0)

# Byte values in the working grid: 35='#' wall (newlines and padding too),
# 0='.' open, 1 = visited from S, 2 = visited from E.
_NL = bytes(35 if i == 10 else 0 if i == 46 else i for i in range(256))
_OPEN = bytes(48 if i == 35 else 49 for i in range(256))
_VA = bytes(49 if i == 1 else 48 for i in range(256))
_VB = bytes(49 if i == 2 else 48 for i in range(256))
_TO1 = bytes(1 if i == 49 else 0 for i in range(256))
_TO2 = bytes(2 if i == 49 else 0 for i in range(256))
_TOFF = bytes(255 if i == 49 else 0 for i in range(256))


def solve(block):
    w = block.find(10) + 1
    if w == 0:
        w = len(block) + 1
    pad = b"#" * w
    base = pad + block.translate(_NL) + pad
    n = len(base)
    grid = bytearray(base)
    s = w + block.find(83)
    e = w + block.find(69)
    grid[s] = 1
    grid[e] = 2
    fa = [s]
    fb = [e]
    da = 0
    db = 0
    can_convert = n > 6000
    trigger = n >> 9
    if trigger < 96:
        trigger = 96

    while True:
        # ---- cell phase: bidirectional BFS, expand the smaller frontier ----
        while fa and fb:
            if can_convert and len(fa) + len(fb) > trigger:
                break
            g = grid
            if len(fa) <= len(fb):
                nf = []
                ap = nf.append
                for p in fa:
                    q = p - 1
                    v = g[q]
                    if not v:
                        g[q] = 1
                        ap(q)
                    elif v == 2:
                        return da + db + 1
                    q = p + 1
                    v = g[q]
                    if not v:
                        g[q] = 1
                        ap(q)
                    elif v == 2:
                        return da + db + 1
                    q = p - w
                    v = g[q]
                    if not v:
                        g[q] = 1
                        ap(q)
                    elif v == 2:
                        return da + db + 1
                    q = p + w
                    v = g[q]
                    if not v:
                        g[q] = 1
                        ap(q)
                    elif v == 2:
                        return da + db + 1
                fa = nf
                da += 1
            else:
                nf = []
                ap = nf.append
                for p in fb:
                    q = p - 1
                    v = g[q]
                    if not v:
                        g[q] = 2
                        ap(q)
                    elif v == 1:
                        return da + db + 1
                    q = p + 1
                    v = g[q]
                    if not v:
                        g[q] = 2
                        ap(q)
                    elif v == 1:
                        return da + db + 1
                    q = p - w
                    v = g[q]
                    if not v:
                        g[q] = 2
                        ap(q)
                    elif v == 1:
                        return da + db + 1
                    q = p + w
                    v = g[q]
                    if not v:
                        g[q] = 2
                        ap(q)
                    elif v == 1:
                        return da + db + 1
                fb = nf
                db += 1
        if not fa or not fb:
            return -1

        # ---- convert to bitset phase ----
        # Bit (n-1-p) represents cell p, so left/right/up/down neighbours are
        # shifts by +1/-1/+w/-w; the newline column and padding rows are
        # walls in the open mask, which stops every wrap-around.
        open_mask = int(grid.translate(_OPEN), 2)
        va = int(grid.translate(_VA), 2)
        vb = int(grid.translate(_VB), 2)
        allowed_a = open_mask & ~va
        allowed_b = open_mask & ~vb
        ba = bytearray(b"0" * n)
        for p in fa:
            ba[p] = 49
        fa_bits = int(ba, 2)
        bb = bytearray(b"0" * n)
        for p in fb:
            bb[p] = 49
        fb_bits = int(bb, 2)

        steps = 0
        while True:
            if steps:
                if steps & 15 == 0:
                    ca = fa_bits.bit_count()
                    cb = fb_bits.bit_count()
                    if ca + cb < 64 or ca > cb * 16 or cb > ca * 16:
                        break
                if steps > 2500:
                    break
            steps += 1
            if fa_bits.bit_count() <= fb_bits.bit_count() if steps & 15 == 1 else da <= db:
                f = ((fa_bits << 1) | (fa_bits >> 1) | (fa_bits << w) | (fa_bits >> w)) & allowed_a
                da += 1
                if f & vb:
                    return da + db
                if not f:
                    return -1
                va |= f
                allowed_a ^= f
                fa_bits = f
            else:
                f = ((fb_bits << 1) | (fb_bits >> 1) | (fb_bits << w) | (fb_bits >> w)) & allowed_b
                db += 1
                if f & va:
                    return da + db
                if not f:
                    return -1
                vb |= f
                allowed_b ^= f
                fb_bits = f

        # ---- convert back to cells and finish there ----
        can_convert = False
        sa = format(va, "b").zfill(n).encode()
        sb = format(vb, "b").zfill(n).encode()
        mask = int.from_bytes(sa.translate(_TOFF), "big") | int.from_bytes(sb.translate(_TOFF), "big")
        merged = (int.from_bytes(base, "big") & ~mask) | int.from_bytes(sa.translate(_TO1), "big") | int.from_bytes(sb.translate(_TO2), "big")
        grid = bytearray(merged.to_bytes(n, "big"))
        fa = []
        text = format(fa_bits, "b").zfill(n)
        i = text.find("1")
        while i >= 0:
            fa.append(i)
            i = text.find("1", i + 1)
        fb = []
        text = format(fb_bits, "b").zfill(n)
        i = text.find("1")
        while i >= 0:
            fb.append(i)
            i = text.find("1", i + 1)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    if data.endswith(b"\n"):
        data = data[:-1]
    answers = [str(solve(block)) for block in data.split(b"\n\n")]
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write("\n".join(answers) + "\n")


main()
