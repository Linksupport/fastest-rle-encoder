import os
import re
import sys
from itertools import groupby

_enc = [str(i).encode() for i in range(1000)]


def _enc_run(L):
    return _enc[L] if L < 1000 else str(L).encode()


_RE = re.compile(rb'(.)\1+')


def _interleave(data):
    n = len(data)
    out = bytearray(2 * n)
    out[0::2] = data
    out[1::2] = b'1' * n
    res = bytearray()
    pos = 0
    for m in _RE.finditer(data):
        s, e = m.start(), m.end()
        if s > pos:
            res += out[2 * pos:2 * s]
        res.append(data[s])
        res.extend(_enc_run(e - s))
        pos = e
    if pos < n:
        res += out[2 * pos:]
    return bytes(res)


def _groupby(data):
    out = bytearray()
    for c, g in groupby(data):
        out.append(c)
        out.extend(_enc_run(len(list(g))))
    return bytes(out)


def _loop(data):
    out = bytearray()
    ap = out.append
    ext = out.extend
    n = len(data)
    i = 0
    while i < n:
        c = data[i]
        j = i + 1
        while j < n and data[j] == c:
            j += 1
        ap(c)
        ext(_enc_run(j - i))
        i = j
    return bytes(out)


def rle(data):
    n = len(data)
    if n < 3000:
        return _loop(data)
    s = data[:2048]
    ratio = (1 + sum(a != b for a, b in zip(s, s[1:]))) / 2048.0
    if ratio > 0.5:
        return _interleave(data)
    if ratio < 0.35:
        return _groupby(data)
    return _loop(data)


def main():
    ipath = None
    if os.path.isdir('/input'):
        try:
            files = os.listdir('/input')
        except OSError:
            files = []
        if files:
            ipath = '/input/' + files[0]
    if ipath is None:
        data = sys.stdin.buffer.read().rstrip(b'\r\n')
        sys.stdout.buffer.write(rle(data))
    else:
        with open(ipath, 'rb') as f:
            data = f.read().rstrip(b'\r\n')
        out_id = files[0].rsplit('.', 1)[0]
        with open('/output/' + out_id + '.out', 'wb') as f:
            f.write(rle(data))


if __name__ == '__main__':
    main()
