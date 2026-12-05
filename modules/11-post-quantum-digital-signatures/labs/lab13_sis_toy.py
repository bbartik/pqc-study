"""Lab 13: The Short Integer Solution (SIS) problem on a toy matrix.

EDUCATIONAL ONLY. Standard library only. The numbers are far too small to be secure.

Learning objectives
  * State SIS: given A, find a short nonzero z with A z = 0 (mod q).
  * Find such a z by brute force on a tiny matrix, and see why that stops scaling.
  * See why a collision in the function x -> A x mod q is exactly an SIS solution.
  * Contrast SIS (find a short kernel vector) with LWE (tell A s + e from random).

Mathematical background
  LWE hides a short secret behind noise: b = A s + e. SIS asks for something different.
  There is no secret and no noise. You are given only A (n rows, m columns, entries mod q)
  and must find a nonzero integer vector z, with every entry small, such that
  A z = 0 mod q. Without the "small" condition this is easy: z = (q, 0, ..., 0) works and
  so does anything from Gaussian elimination. The shortness is what makes it hard.
  Lattice view: the set of all z with A z = 0 mod q is a lattice (it contains q times every
  unit vector). SIS is the problem of finding a short nonzero vector in it.
  Ajtai's hash: h(x) = A x mod q, for x with entries 0 or 1. If m is large enough the
  function compresses (more inputs than outputs), so collisions exist. Two inputs x and
  x' with the same hash give z = x - x' with entries in {-1, 0, 1} and A z = 0: a short
  SIS solution. So finding collisions is as hard as finding short kernel vectors.
  ML-DSA relies on the module version (Module-SIS) to stop forgeries.
  Here n = 2, q = 32, m = 12. The matrix comes from SHAKE128 so it is reproducible.

Expected output
  A (2 x 12), q = 32:
      [2, 14, 20, 30, 25, 0, 21, 5, 21, 26, 10, 31]
      [2, 7, 2, 1, 5, 30, 29, 25, 16, 16, 0, 10]
  brute force, entries in {-1,0,1}: 531440 short nonzero z checked
  solutions found: 3^12 = 531441 vectors, 544 satisfy A z = 0 mod 32
  first solution: [-1, -1, -1, -1, -1, 1, -1, 0, 0, -1, 1, 0] check A z mod 32 = [0, 0]
  pigeonhole: 2^12 = 4096 inputs, only 32^2 = 1024 possible hashes, so a collision must exist
  collision: x = [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0], x' = [0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1], both hash to [25, 0]
  z = x - x' has entries in {-1,0,1} and A z mod 32 = [0, 0]
  work for brute force: 3^m candidates. m=12: 531,441. m=256: 1.39e+122.

Exercises
  1. Use only the first 8 columns of A. Compare the number of solutions for bound 1 and bound 2.
     Why does the count jump?
  2. Why does the pigeonhole argument need m * log2(2) > n * log2(q)? Compute the smallest m.
  3. Change A so one row is all zeros mod q. What happens to the number of solutions?
"""
from hashlib import shake_128
from itertools import product

Q = 32
N = 2
M = 12


def make_matrix(n=N, m=M, q=Q, label=b"lab13"):
    """Reproducible matrix with entries in [0, q) from SHAKE128 (q is a power of two)."""
    stream = shake_128(label).digest(n * m)
    return [[stream[i * m + j] % q for j in range(m)] for i in range(n)]


def mat_vec(A, z, q=Q):
    """A z mod q for a column vector z."""
    return [sum(a * x for a, x in zip(row, z)) % q for row in A]


def short_kernel(A, bound=1, q=Q):
    """All nonzero z with entries in [-bound, bound] and A z = 0 mod q (brute force)."""
    m = len(A[0])
    sols = []
    checked = 0
    for z in product(range(-bound, bound + 1), repeat=m):
        if not any(z):
            continue
        checked += 1
        if not any(mat_vec(A, z, q)):
            sols.append(list(z))
    return sols, checked


def ajtai_collision(A, q=Q):
    """Find x != x' in {0,1}^m with A x = A x' mod q."""
    m = len(A[0])
    seen = {}
    for x in product((0, 1), repeat=m):
        h = tuple(mat_vec(A, x, q))
        if h in seen:
            return list(seen[h]), list(x), list(h)
        seen[h] = x
    return None


def main() -> None:
    A = make_matrix()
    print(f"A ({N} x {M}), q = {Q}:")
    for row in A:
        print("   ", row)
    sols, checked = short_kernel(A, 1)
    print(f"brute force, entries in {{-1,0,1}}: {checked} short nonzero z checked")
    print(f"solutions found: 3^{M} = {3 ** M} vectors, {len(sols)} satisfy A z = 0 mod {Q}")
    z = sols[0]
    print("first solution:", z, "check A z mod 32 =", mat_vec(A, z))
    print(f"pigeonhole: 2^{M} = {2 ** M} inputs, only {Q}^{N} = {Q ** N} possible hashes, so a collision must exist")
    x, xp, h = ajtai_collision(A)
    print(f"collision: x = {x}, x' = {xp}, both hash to {h}")
    d = [a - b for a, b in zip(x, xp)]
    print("z = x - x' has entries in {-1,0,1} and A z mod 32 =", mat_vec(A, d))
    print(f"work for brute force: 3^m candidates. m=12: {3 ** 12:,}. m=256: {3 ** 256:.2e}.")


if __name__ == "__main__":
    main()
