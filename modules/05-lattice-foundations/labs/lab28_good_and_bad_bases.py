"""Lab 28: Good and bad bases of a lattice, Babai rounding, and Gauss reduction.

EDUCATIONAL ONLY. Standard library only. Two-dimensional toy lattices. Not for production.
Run: python3 lab28_good_and_bad_bases.py

Learning objectives
  * See that one lattice has many bases, some short and nearly orthogonal, some long and skewed.
  * Measure basis quality with the Hadamard ratio.
  * Solve the closest-vector problem by Babai rounding, and watch it work with a good basis and fail with a bad one.
  * Turn a bad basis into a good one with Gauss (Lagrange) reduction, and find the shortest vector.

Mathematical background
  A lattice is all integer combinations of basis vectors b1, b2. Replacing the basis by U * B, where
  U is an integer matrix with determinant +1 or -1 (unimodular), gives the same lattice.
  The Hadamard ratio is sqrt(|det B| / (|b1| |b2|)) in two dimensions. It is 1 for an orthogonal
  basis and near 0 for a skewed one.
  Babai rounding: to find a lattice point near a target t, write t = c1 b1 + c2 b2 with real c,
  round each c to the nearest integer, and return that combination. It is correct when the
  error t - v lies inside the box spanned by the basis vectors scaled by 1/2, which a short,
  nearly orthogonal basis makes large and a skewed basis makes thin.
  Gauss reduction repeatedly subtracts the best integer multiple of the shorter vector from the longer, and swaps.
  In high dimension, finding a good basis from a bad one is the hard problem lattice cryptography relies on;
  in two dimensions it is easy, so this lab shows the idea and not the difficulty.

Expected output
  good basis: [[7, 1], [-1, 6]]  det = 43
  bad basis : [[32, 23], [45, 31]]  det = -43 (same lattice: |det| equal and U unimodular)
  Hadamard ratio good = 1.000, bad = 0.141
  closest vector with noise up to 2.5 per coordinate, 2000 trials:
    Babai with the good basis finds the right point 100.0% of the time
    Babai with the bad basis  finds the right point 19.7% of the time
  Gauss reduction of the bad basis: [[-1, 6], [-7, -1]] after 3 steps; Hadamard ratio 1.000
  shortest nonzero vector by brute force: [1, -6], length 6.083; first reduced vector: [-1, 6], length 6.083
  Babai with the Gauss-reduced basis: 100.0%

Exercises
  1. Change U to another unimodular matrix with larger entries. How does the Hadamard ratio of the bad basis change?
  2. Add noise of size 6 instead of 2.5 in main(). How often does Babai rounding succeed with the good basis?
  3. Why is knowing the good basis like holding a trapdoor, and what does an attacker with only the bad basis face?
"""
import math
import random
from fractions import Fraction

GOOD = [[7, 1], [-1, 6]]
U = [[5, 3], [7, 4]]  # determinant 5*4 - 3*7 = -1, so unimodular


def matmul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]


def det2(B):
    return B[0][0] * B[1][1] - B[0][1] * B[1][0]


def norm(v):
    return math.hypot(*v)


def hadamard_ratio(B):
    return math.sqrt(abs(det2(B)) / (norm(B[0]) * norm(B[1])))


def babai_round(B, t):
    """Return the lattice point found by rounding the coordinates of t in basis B (rows)."""
    d = Fraction(det2(B))
    # solve c1*b1 + c2*b2 = t by Cramer's rule
    c1 = Fraction(t[0] * B[1][1] - t[1] * B[1][0]) / d
    c2 = Fraction(B[0][0] * t[1] - B[0][1] * t[0]) / d
    r1, r2 = round(c1), round(c2)
    return [r1 * B[0][0] + r2 * B[1][0], r1 * B[0][1] + r2 * B[1][1]]


def gauss_reduce(B):
    """Return (reduced basis, number of steps)."""
    u, v = list(B[0]), list(B[1])
    steps = 0
    while True:
        if norm(u) > norm(v):
            u, v = v, u
        m = round((u[0] * v[0] + u[1] * v[1]) / (u[0] ** 2 + u[1] ** 2))
        if m == 0:
            return [u, v], steps
        v = [v[0] - m * u[0], v[1] - m * u[1]]
        steps += 1


def shortest_vector_bruteforce(B, bound=40):
    best = None
    for a in range(-bound, bound + 1):
        for b in range(-bound, bound + 1):
            if a == 0 and b == 0:
                continue
            v = [a * B[0][0] + b * B[1][0], a * B[0][1] + b * B[1][1]]
            if best is None or norm(v) < norm(best):
                best = v
    return best


def main() -> None:
    bad = matmul(U, GOOD)
    print("good basis:", GOOD, " det =", det2(GOOD))
    print("bad basis :", bad, " det =", det2(bad), "(same lattice: |det| equal and U unimodular)")
    print(f"Hadamard ratio good = {hadamard_ratio(GOOD):.3f}, bad = {hadamard_ratio(bad):.3f}")
    rng = random.Random(28)
    trials, ok_good, ok_bad = 2000, 0, 0
    for _ in range(trials):
        a, b = rng.randint(-20, 20), rng.randint(-20, 20)
        v = [a * GOOD[0][0] + b * GOOD[1][0], a * GOOD[0][1] + b * GOOD[1][1]]
        t = [v[0] + rng.uniform(-2.5, 2.5), v[1] + rng.uniform(-2.5, 2.5)]
        ok_good += babai_round(GOOD, [Fraction(t[0]), Fraction(t[1])]) == v
        ok_bad += babai_round(bad, [Fraction(t[0]), Fraction(t[1])]) == v
    print(f"closest vector with noise up to 2.5 per coordinate, {trials} trials:")
    print(f"  Babai with the good basis finds the right point {ok_good / trials:.1%} of the time")
    print(f"  Babai with the bad basis  finds the right point {ok_bad / trials:.1%} of the time")
    red, steps = gauss_reduce(bad)
    print(f"Gauss reduction of the bad basis: {red} after {steps} steps; Hadamard ratio {hadamard_ratio(red):.3f}")
    sv = shortest_vector_bruteforce(GOOD)
    print(f"shortest nonzero vector by brute force: {sv}, length {norm(sv):.3f}; first reduced vector: {red[0]}, length {norm(red[0]):.3f}")
    ok_red = 0
    rng = random.Random(28)
    for _ in range(trials):
        a, b = rng.randint(-20, 20), rng.randint(-20, 20)
        v = [a * GOOD[0][0] + b * GOOD[1][0], a * GOOD[0][1] + b * GOOD[1][1]]
        t = [v[0] + rng.uniform(-2.5, 2.5), v[1] + rng.uniform(-2.5, 2.5)]
        ok_red += babai_round(red, [Fraction(t[0]), Fraction(t[1])]) == v
    print(f"Babai with the Gauss-reduced basis: {ok_red / trials:.1%}")


if __name__ == "__main__":
    main()
