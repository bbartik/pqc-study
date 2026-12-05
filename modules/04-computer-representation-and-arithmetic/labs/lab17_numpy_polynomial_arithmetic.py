"""Lab 17: Polynomial arithmetic in NumPy, and the dtype trap.

EDUCATIONAL ONLY. Needs NumPy (pip install numpy). Not constant-time, not for production.
Run: python3 lab17_numpy_polynomial_arithmetic.py

Learning objectives
  * Store polynomial coefficients as NumPy arrays and add them with one vector operation.
  * Multiply in Z_q[x]/(x^n + 1) with NumPy and check it against the pure-Python schoolbook method.
  * Watch an int16 array silently overflow, and fix it by choosing the dtype from a bound.
  * Compare the two implementations on the same fixed-seed inputs.

Mathematical background
  A polynomial a_0 + a_1 x + ... + a_(n-1) x^(n-1) is the array [a_0, ..., a_(n-1)].
  Ordinary multiplication is a convolution, with 2n - 1 coefficients. Reducing modulo
  x^n + 1 uses x^n = -1: coefficient k >= n folds onto k - n with its sign flipped.
  NumPy arrays have a fixed dtype and do NOT raise on overflow for integer arrays; they wrap.
  So every intermediate must be wide enough: n * (q-1)^2 < 2^63 holds for n = 256, q = 3329,
  but not for int16 or int32 when coefficients are plain residues.

Expected output
  a = [1480, 1921, 1968, 1167, 1707, 928, 1829, 23]
  b = [1677, 2693, 2912, 1060, 974, 2600, 911, 41]
  schoolbook   : [1584, 538, 860, 1129, 739, 3167, 2317, 2821]
  numpy int64  : [1584, 538, 860, 1129, 739, 3167, 2317, 2821]
  agree        : True
  numpy int16  : [994, 2961, 1667, 163, 1703, 1432, 2197, 2977]
  agree        : False (int16 wrapped silently, no error was raised)
  a + b mod q  : [3157, 1285, 1551, 2227, 2681, 199, 2740, 64]
  n = 256 int64 matches schoolbook: True
  n = 256 int32 matches schoolbook: True
  worst case (all coefficients q-1), n = 256, int32 matches schoolbook: False
  worst case, int64 matches schoolbook: True
  largest possible convolution term, n = 256: 2835349504  int64 max: 9223372036854775807

Exercises
  1. Random inputs with n = 256 usually fit int32, yet the all-(q-1) input does not. Why is a test on
     random data not enough to prove an implementation safe? (Use the bound from lab 16.)
  2. Make the inputs centered (-q/2, q/2]. How much smaller is the largest intermediate value?
  3. Time poly_mul_numpy against poly_mul_schoolbook for n = 256. What is the speed ratio, and why?
"""
import random

import numpy as np

Q, N = 3329, 8
DTYPE_BAD = np.int16


def poly_mul_schoolbook(a, b, q=Q):
    """Pure Python reference: O(n^2) products, folding x^n = -1."""
    n = len(a)
    out = [0] * n
    for i in range(n):
        for j in range(n):
            k = i + j
            if k < n:
                out[k] = (out[k] + a[i] * b[j]) % q
            else:
                out[k - n] = (out[k - n] - a[i] * b[j]) % q
    return out


def poly_mul_numpy(a, b, q=Q, dtype=np.int64):
    """Convolve, then fold the top half onto the bottom with a sign flip, then reduce mod q."""
    a = np.asarray(a, dtype=dtype)
    b = np.asarray(b, dtype=dtype)
    n = len(a)
    full = np.convolve(a, b)  # 2n - 1 coefficients, in the same dtype
    out = np.zeros(n, dtype=dtype)
    out[:] = full[:n]
    out[: n - 1] -= full[n:]
    return np.mod(out, q).astype(np.int64)


def main() -> None:
    rng = random.Random(16)
    a = [rng.randrange(Q) for _ in range(N)]
    b = [rng.randrange(Q) for _ in range(N)]
    print("a =", a)
    print("b =", b)
    s = poly_mul_schoolbook(a, b)
    print("schoolbook   :", s)
    print("numpy int64  :", poly_mul_numpy(a, b).tolist())
    print("agree        :", s == poly_mul_numpy(a, b).tolist())
    bad = poly_mul_numpy(a, b, dtype=DTYPE_BAD)
    print("numpy int16  :", bad.tolist())
    print("agree        :", s == bad.tolist(), "(int16 wrapped silently, no error was raised)")
    add = np.mod(np.asarray(a) + np.asarray(b), Q)
    print("a + b mod q  :", add.tolist())
    big = 256
    a2 = [rng.randrange(Q) for _ in range(big)]
    b2 = [rng.randrange(Q) for _ in range(big)]
    print("n = 256 int64 matches schoolbook:", poly_mul_numpy(a2, b2).tolist() == poly_mul_schoolbook(a2, b2))
    print("n = 256 int32 matches schoolbook:", poly_mul_numpy(a2, b2, dtype=np.int32).tolist() == poly_mul_schoolbook(a2, b2))
    worst = [Q - 1] * big
    print("worst case (all coefficients q-1), n = 256, int32 matches schoolbook:",
          poly_mul_numpy(worst, worst, dtype=np.int32).tolist() == poly_mul_schoolbook(worst, worst))
    print("worst case, int64 matches schoolbook:", poly_mul_numpy(worst, worst).tolist() == poly_mul_schoolbook(worst, worst))
    print("largest possible convolution term, n = 256:", 256 * (Q - 1) ** 2, " int64 max:", np.iinfo(np.int64).max)


if __name__ == "__main__":
    main()
