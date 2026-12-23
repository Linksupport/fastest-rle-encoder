import random
import subprocess
import sys
import time

PY = sys.executable


def naive(data):
    out = bytearray()
    n = len(data)
    i = 0
    while i < n:
        c = data[i]
        j = i + 1
        while j < n and data[j] == c:
            j += 1
        out.append(c)
        out += str(j - i).encode()
        i = j
    return bytes(out)


def run(data):
    p = subprocess.run([PY, '-P', '-s', 'main.py'], input=data + b'\n',
                       capture_output=True)
    return p.stdout


def check(data):
    got = run(data)
    exp = naive(data)
    if got != exp:
        print("FAIL")
        print("input:", data[:100])
        print("got :", got[:100])
        print("exp :", exp[:100])
        sys.exit(1)


def main():
    ok = 0
    fails = 0

    fixed = [
        b'aaabbc',
        b'abcd',
        b'zzzzzzzzzz',
        b'abba',
        b'a',
        b'ab',
        b'aaaaa',
        b'aabbaa',
        b'',
        b'abcabc',
        b'aaabbbccc',
    ]
    for d in fixed:
        check(d)
        ok += 1

    rng = random.Random(2026)
    alpha = bytearray(range(97, 123))
    for _ in range(600):
        n = rng.randint(1, 2000)
        kind = rng.randint(0, 3)
        if kind == 0:
            d = bytes(rng.choices(alpha, k=n))
        elif kind == 1:
            L = rng.randint(1, 20)
            d = bytes([rng.choice(alpha)]) * L
        elif kind == 2:
            d = bytearray()
            while len(d) < n:
                L = rng.randint(1, 10)
                d += bytes([rng.choice(alpha)]) * L
            d = bytes(d[:n])
        else:
            d = bytes([rng.choice(alpha)]) * n
        check(d)
        ok += 1

    print(f"pass: {ok} correct / {fails} fail")

    N = 900000
    shapes = {
        "all_same": b'a' * N,
        "alt2": b'ab' * (N // 2),
        "cycle26": bytes(alpha) * (N // 26),
        "random": bytes(rng.choices(alpha, k=N)),
        "run2": b'aabb' * (N // 4),
        "run5": (b'a' * 5 + b'b' * 5) * (N // 10),
        "run50": (b'a' * 50 + b'b' * 50) * (N // 100),
    }
    m = bytearray()
    while len(m) < N:
        L = rng.randint(1, 60)
        m += bytes([rng.choice(alpha)]) * L
    shapes["mixed"] = bytes(m[:N])

    for name, d in shapes.items():
        check(d)
        ok += 1
        best = 1e9
        for _ in range(5):
            t = time.perf_counter()
            run(d)
            dt = time.perf_counter() - t
            if dt < best:
                best = dt
        print(f"shape {name:10} time {best:.4f}s (incl. startup)")

    print(f"total pass: {ok}")


if __name__ == '__main__':
    main()
