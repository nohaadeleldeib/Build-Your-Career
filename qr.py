"""
Small, dependency-free QR Code generator (Model 2, byte mode, ECC level M,
versions 1-10) that outputs an SVG string.

It exists so the project has NO extra dependency for QR codes and works the
same on a laptop and on any hosting provider. It is verified in tests by
decoding the generated images with an independent QR reader.

Usage:
    svg = make_qr_svg("https://example.com/j/abc123")
"""

# Level M: error-correction codewords per block and number of blocks, v1..v10
_ECC_PER_BLOCK = [None, 10, 16, 26, 18, 24, 16, 18, 22, 22, 26]
_NUM_BLOCKS = [None, 1, 1, 1, 2, 2, 4, 4, 4, 5, 5]
_MAX_VERSION = 10
_FORMAT_ECC_BITS_M = 0  # level M indicator


# ---------------------------------------------------------------- GF(256) / RS
def _rs_multiply(x, y):
    z = 0
    for i in range(7, -1, -1):
        z = (z << 1) ^ ((z >> 7) * 0x11D)
        z ^= ((y >> i) & 1) * x
    return z


def _rs_divisor(degree):
    result = [0] * (degree - 1) + [1]
    root = 1
    for _ in range(degree):
        for j in range(degree):
            result[j] = _rs_multiply(result[j], root)
            if j + 1 < degree:
                result[j] ^= result[j + 1]
        root = _rs_multiply(root, 0x02)
    return result


def _rs_remainder(data, divisor):
    result = [0] * len(divisor)
    for b in data:
        factor = b ^ result.pop(0)
        result.append(0)
        for i, coef in enumerate(divisor):
            result[i] ^= _rs_multiply(coef, factor)
    return result


# ------------------------------------------------------------------ capacities
def _num_raw_data_modules(ver):
    result = (16 * ver + 128) * ver + 64
    if ver >= 2:
        numalign = ver // 7 + 2
        result -= (25 * numalign - 10) * numalign - 55
        if ver >= 7:
            result -= 36
    return result


def _num_data_codewords(ver):
    return (_num_raw_data_modules(ver) // 8
            - _ECC_PER_BLOCK[ver] * _NUM_BLOCKS[ver])


def _alignment_positions(ver):
    if ver == 1:
        return []
    numalign = ver // 7 + 2
    step = (ver * 4 + numalign * 2 + 1) // (numalign * 2 - 2) * 2
    size = ver * 4 + 17
    result = [size - 7 - i * step for i in range(numalign - 1)] + [6]
    return list(reversed(result))


# ---------------------------------------------------------------------- encode
def _build_codewords(data_bytes, ver):
    bits = []

    def put(value, length):
        for i in range(length - 1, -1, -1):
            bits.append((value >> i) & 1)

    put(0b0100, 4)                                  # byte mode
    put(len(data_bytes), 8 if ver <= 9 else 16)     # char count
    for b in data_bytes:
        put(b, 8)

    capacity_bits = _num_data_codewords(ver) * 8
    put(0, min(4, capacity_bits - len(bits)))       # terminator
    while len(bits) % 8:
        bits.append(0)
    pad = 0xEC
    while len(bits) < capacity_bits:
        put(pad, 8)
        pad ^= 0xEC ^ 0x11

    data = [int("".join(map(str, bits[i:i + 8])), 2)
            for i in range(0, len(bits), 8)]

    # split into blocks, add ECC, interleave
    numblocks = _NUM_BLOCKS[ver]
    ecclen = _ECC_PER_BLOCK[ver]
    rawcw = _num_raw_data_modules(ver) // 8
    numshort = numblocks - rawcw % numblocks
    shortlen = rawcw // numblocks
    divisor = _rs_divisor(ecclen)
    blocks = []
    k = 0
    for i in range(numblocks):
        datlen = shortlen - ecclen + (0 if i < numshort else 1)
        dat = data[k:k + datlen]
        k += datlen
        ecc = _rs_remainder(dat, divisor)
        if i < numshort:
            dat = dat + [0]  # placeholder so columns line up (skipped below)
        blocks.append((dat, ecc, i < numshort))

    result = []
    for i in range(len(blocks[-1][0])):
        for dat, _ecc, is_short in blocks:
            if i == len(dat) - 1 and is_short:
                continue  # placeholder column of short blocks
            result.append(dat[i])
    for i in range(ecclen):
        for _dat, ecc, _s in blocks:
            result.append(ecc[i])
    return result


# ---------------------------------------------------------------------- matrix
class _Matrix:
    def __init__(self, ver):
        self.ver = ver
        self.size = ver * 4 + 17
        n = self.size
        self.modules = [[False] * n for _ in range(n)]
        self.is_func = [[False] * n for _ in range(n)]
        self._draw_function_patterns()

    def _set_func(self, x, y, dark):
        self.modules[y][x] = dark
        self.is_func[y][x] = True

    def _draw_function_patterns(self):
        n = self.size
        for i in range(n):
            self._set_func(6, i, i % 2 == 0)
            self._set_func(i, 6, i % 2 == 0)
        for cx, cy in ((3, 3), (n - 4, 3), (3, n - 4)):
            self._draw_finder(cx, cy)
        pos = _alignment_positions(self.ver)
        for i, px in enumerate(pos):
            for j, py in enumerate(pos):
                if (i == 0 and j == 0) or (i == 0 and j == len(pos) - 1) \
                        or (i == len(pos) - 1 and j == 0):
                    continue
                self._draw_alignment(px, py)
        self._draw_format(0)  # reserve area
        self._draw_version()

    def _draw_finder(self, cx, cy):
        n = self.size
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                x, y = cx + dx, cy + dy
                if 0 <= x < n and 0 <= y < n:
                    dist = max(abs(dx), abs(dy))
                    self._set_func(x, y, dist not in (2, 4))

    def _draw_alignment(self, cx, cy):
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                self._set_func(cx + dx, cy + dy, max(abs(dx), abs(dy)) != 1)

    def _draw_format(self, mask):
        data = (_FORMAT_ECC_BITS_M << 3) | mask
        rem = data
        for _ in range(10):
            rem = (rem << 1) ^ ((rem >> 9) * 0x537)
        bits = ((data << 10) | rem) ^ 0x5412
        n = self.size

        def bit(i):
            return ((bits >> i) & 1) != 0

        for i in range(0, 6):
            self._set_func(8, i, bit(i))
        self._set_func(8, 7, bit(6))
        self._set_func(8, 8, bit(7))
        self._set_func(7, 8, bit(8))
        for i in range(9, 15):
            self._set_func(14 - i, 8, bit(i))
        for i in range(0, 8):
            self._set_func(n - 1 - i, 8, bit(i))
        for i in range(8, 15):
            self._set_func(8, n - 15 + i, bit(i))
        self._set_func(8, n - 8, True)  # always-dark module

    def _draw_version(self):
        if self.ver < 7:
            return
        rem = self.ver
        for _ in range(12):
            rem = (rem << 1) ^ ((rem >> 11) * 0x1F25)
        bits = (self.ver << 12) | rem
        n = self.size
        for i in range(18):
            dark = ((bits >> i) & 1) != 0
            a = n - 11 + i % 3
            b = i // 3
            self._set_func(a, b, dark)
            self._set_func(b, a, dark)

    def draw_codewords(self, data):
        n = self.size
        i = 0
        total_bits = len(data) * 8
        right = n - 1
        while right >= 1:
            if right == 6:
                right = 5
            for vert in range(n):
                for j in range(2):
                    x = right - j
                    upward = ((right + 1) & 2) == 0
                    y = (n - 1 - vert) if upward else vert
                    if not self.is_func[y][x] and i < total_bits:
                        self.modules[y][x] = \
                            ((data[i >> 3] >> (7 - (i & 7))) & 1) != 0
                        i += 1
            right -= 2

    def apply_mask(self, mask):
        n = self.size
        funcs = (
            lambda x, y: (x + y) % 2 == 0,
            lambda x, y: y % 2 == 0,
            lambda x, y: x % 3 == 0,
            lambda x, y: (x + y) % 3 == 0,
            lambda x, y: (x // 3 + y // 2) % 2 == 0,
            lambda x, y: x * y % 2 + x * y % 3 == 0,
            lambda x, y: (x * y % 2 + x * y % 3) % 2 == 0,
            lambda x, y: ((x + y) % 2 + x * y % 3) % 2 == 0,
        )
        f = funcs[mask]
        for y in range(n):
            for x in range(n):
                if not self.is_func[y][x] and f(x, y):
                    self.modules[y][x] = not self.modules[y][x]

    def penalty(self):
        n = self.size
        m = self.modules
        score = 0
        # rule 1: runs of 5+ same-colour modules in rows / columns
        for transpose in (False, True):
            for a in range(n):
                run = 1
                for b in range(1, n):
                    cur = m[b][a] if transpose else m[a][b]
                    prev = m[b - 1][a] if transpose else m[a][b - 1]
                    if cur == prev:
                        run += 1
                        if run == 5:
                            score += 3
                        elif run > 5:
                            score += 1
                    else:
                        run = 1
        # rule 2: 2x2 blocks
        for y in range(n - 1):
            for x in range(n - 1):
                if m[y][x] == m[y][x + 1] == m[y + 1][x] == m[y + 1][x + 1]:
                    score += 3
        # rule 4: dark/light balance
        dark = sum(row.count(True) for row in m)
        total = n * n
        k = abs(dark * 20 - total * 10) // total  # steps of 5%
        score += k * 10
        return score


def make_qr_matrix(text):
    data_bytes = text.encode("utf-8")
    ver = None
    for v in range(1, _MAX_VERSION + 1):
        needed_bits = 4 + (8 if v <= 9 else 16) + 8 * len(data_bytes)
        if needed_bits <= _num_data_codewords(v) * 8:
            ver = v
            break
    if ver is None:
        raise ValueError("Text is too long for this QR generator.")

    codewords = _build_codewords(data_bytes, ver)

    best = None
    for mask in range(8):
        mx = _Matrix(ver)
        mx.draw_codewords(codewords)
        mx.apply_mask(mask)
        mx._draw_format(mask)
        p = mx.penalty()
        if best is None or p < best[0]:
            best = (p, mx)
    return best[1].modules


def make_qr_svg(text, border=4, dark="#000000", light="#FFFFFF"):
    modules = make_qr_matrix(text)
    n = len(modules)
    size = n + border * 2
    parts = []
    for y, row in enumerate(modules):
        x = 0
        while x < n:
            if row[x]:
                start = x
                while x < n and row[x]:
                    x += 1
                parts.append(f"M{start + border} {y + border}h{x - start}v1h-{x - start}z")
            else:
                x += 1
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" '
        f'shape-rendering="crispEdges" role="img" aria-label="QR code">'
        f'<rect width="{size}" height="{size}" fill="{light}"/>'
        f'<path d="{"".join(parts)}" fill="{dark}"/></svg>'
    )
