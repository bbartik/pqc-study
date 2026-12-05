"""Worked solutions for the exercises in this module's labs.

Each function returns the answer so the tests can check it. Read the lab, try the exercise
yourself, then compare. Run: python3 solutions_m06.py
"""
import pathlib, sys
_MODULES = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lab09_polynomial_arithmetic as l9


def sol_9_1():
    """x^3 * x = x^4 = -1 in this ring, i.e. [16, 0, 0, 0] mod 17."""
    return l9.poly_mul_ring([0, 0, 0, 1], [0, 1, 0, 0], 17)


def sol_9_2():
    """Over Z_5, x^2 + 1 = (x - 2)(x + 2), so the ring is a product of two copies of Z_5.
    Products of fields have no nonzero element whose square is 0. Brute force confirms."""
    q, n = 5, 2
    found = []
    for a in range(q):
        for b in range(q):
            if (a, b) != (0, 0) and l9.poly_mul_ring([a, b], [a, b], q) == [0, 0]:
                found.append([a, b])
    return found


def sol_9_3():
    """256 * 256 = 65,536 coefficient multiplications (the NTT needs about 256 * 8 / 2)."""
    return 256 * 256


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("sol_"):
            print(name, "->", fn())
