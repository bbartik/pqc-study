"""Worked solutions for the exercises in this module's labs.

Each function returns the answer so the tests can check it. Read the lab, try the exercise
yourself, then compare. Run: python3 solutions_m09.py
"""
import pathlib, random, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lab30_ntt_from_scratch as l30
from lab09_polynomial_arithmetic import poly_mul_ring


def sol_30_1():
    """q = 97 has 96 = 2^5 * 3, so a 16th root of unity exists; find_psi returns the smallest one."""
    psi = l30.find_psi(97, 8)
    a, b = [1, 2, 3, 4, 5, 6, 7, 8], [8, 7, 6, 5, 4, 3, 2, 1]
    return psi, l30.poly_mul_ntt(a, b, 97, psi) == poly_mul_ring(a, b, 97)


def sol_30_2():
    """Time both for n = 256. The ratio varies by machine, so only its direction is asserted in tests."""
    rng = random.Random(30)
    q, n = 12289, 256
    psi = l30.find_psi(q, n)
    x = [rng.randrange(q) for _ in range(n)]
    y = [rng.randrange(q) for _ in range(n)]
    t0 = time.perf_counter(); r1 = l30.poly_mul_ntt(x, y, q, psi); t1 = time.perf_counter()
    r2 = poly_mul_ring(x, y, q); t2 = time.perf_counter()
    return r1 == r2, (t2 - t1) / (t1 - t0)


def sol_30_3():
    """3328 = 2^8 * 13, so 512 does not divide q - 1: no 512th root exists. ML-KEM uses the 256th root 17 and 128 quadratic factors."""
    try:
        l30.find_psi(3329, 256)
    except ValueError:
        return True
    return False


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("sol_"):
            print(name, "->", fn())
