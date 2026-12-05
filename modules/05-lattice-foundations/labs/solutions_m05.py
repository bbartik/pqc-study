"""Worked solutions for the exercises in this module's labs.

Each function returns the answer so the tests can check it. Read the lab, try the exercise
yourself, then compare. Run: python3 solutions_m05.py
"""
import pathlib, random, sys
from fractions import Fraction
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lab28_good_and_bad_bases as l28


def sol_28_1():
    """U = [[11, 7], [3, 2]] has determinant 22 - 21 = 1, so it is unimodular; the bad basis is even more skewed."""
    bad = l28.matmul([[11, 7], [3, 2]], l28.GOOD)
    return l28.det2([[11, 7], [3, 2]]), round(l28.hadamard_ratio(bad), 3)


def sol_28_2():
    """With noise up to 6 per coordinate Babai rounding on the good basis starts to fail."""
    rng = random.Random(28)
    ok, trials = 0, 2000
    for _ in range(trials):
        a, b = rng.randint(-20, 20), rng.randint(-20, 20)
        v = [a * 7 - b, a + 6 * b]
        t = [v[0] + rng.uniform(-6, 6), v[1] + rng.uniform(-6, 6)]
        ok += l28.babai_round(l28.GOOD, [Fraction(t[0]), Fraction(t[1])]) == v
    return round(ok / trials, 2)


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("sol_"):
            print(name, "->", fn())
