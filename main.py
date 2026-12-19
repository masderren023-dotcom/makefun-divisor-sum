import os
from math import gcd
from random import Random

SMALL = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61,
         67, 71, 73, 79, 83, 89, 97]
BASES = [2, 325, 9375, 28178, 450775, 9780504, 1795265022]


def is_prime(n):
    if n < 2:
        return False
    for p in SMALL:
        if n % p == 0:
            return n == p
    d = n - 1
    r = (d & -d).bit_length() - 1
    d >>= r
    for a in BASES:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def pollard(n, rng):
    if n % 2 == 0:
        return 2
    while True:
        y = rng.randrange(1, n)
        c = rng.randrange(1, n)
        m = 128
        g = r = q = 1
        x = ys = 0
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(m, r - k)):
                    y = (y * y + c) % n
                    q = q * abs(x - y) % n
                g = gcd(q, n)
                k += m
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(abs(x - ys), n)
        if g != n:
            return g


def factor(n, rng, out):
    if n == 1:
        return
    if is_prime(n):
        out[n] = out.get(n, 0) + 1
        return
    d = pollard(n, rng)
    factor(d, rng, out)
    factor(n // d, rng, out)


RNG = Random(0x5EED)


def sigma(n, cache):
    hit = cache.get(n)
    if hit is not None:
        return hit
    x = n
    fac = {}
    for p in SMALL:
        if p * p > x:
            break
        while x % p == 0:
            fac[p] = fac.get(p, 0) + 1
            x //= p
    if x > 1:
        factor(x, RNG, fac)
    total = 1
    for p, e in fac.items():
        total *= (pow(p, e + 1) - 1) // (p - 1)
    cache[n] = total
    return total


def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    name = next(f for f in os.listdir(in_dir) if f.endswith('.in'))
    with open(os.path.join(in_dir, name), 'rb') as fh:
        nums = list(map(int, fh.read().split()))
    cache = {}
    answers = [str(sigma(x, cache)) for x in nums[1:1 + nums[0]]] if nums else []
    with open(os.path.join(out_dir, name[:-3] + '.out'), 'w') as fh:
        fh.write('\n'.join(answers) + ('\n' if answers else ''))


main()
