"""Lab 9: Polynomial arithmetic in Z_q[x]/(x^n + 1).

EDUCATIONAL ONLY. Standard library only.

Learning objectives
  * Add and multiply polynomials stored as coefficient lists.
  * Apply the negacyclic wrap rule x^n = -1 so products stay n coefficients long.
  * Check the worked example from the math chapter by machine.
  * Count the cost of schoolbook multiplication (n^2) and see why the NTT matters.

Mathematical background
  A polynomial a0 + a1 x + ... + a(n-1) x^(n-1) is stored as [a0, a1, ..., a(n-1)].
  Multiplying two such lists gives up to 2n - 1 coefficients. In the ring
  Z_q[x]/(x^n + 1) we replace x^n by -1, so the coefficient at position n + k folds
  back onto position k with its sign flipped. ML-KEM uses n = 256 and q = 3329;
  this lab uses n = 4 and q = 17 so you can check every step by hand.

Expected output
  a = [1, 2, 0, 3]  b = [4, 0, 1, 0]  q = 17  n = 4
  a + b            = [5, 2, 1, 3]
  full product     = [4, 8, 1, 14, 0, 3, 0] (length 7 )
  ring product     = [4, 5, 1, 14] (length 4 ; x^4 = -1 folded the top terms)
  x^3 * x          = [16, 0, 0, 0] = -1 mod 17 = [16, 0, 0, 0]
  schoolbook cost  = n^2 = 16 multiplications; for n = 256 that is 65536

Exercises
  1. Multiply x^3 by x. What does the ring say the answer is?
  2. Find a nonzero polynomial whose square is 0 mod (x^2 + 1) over Z_5, if one exists.
  3. How many coefficient multiplications does schoolbook multiplication need for n = 256?
"""

def poly_add(a, b, q):
    return [(x + y) % q for x, y in zip(a, b)]


def poly_mul_full(a, b, q):
    """Ordinary polynomial product (length len(a)+len(b)-1), coefficients mod q."""
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] = (out[i + j] + x * y) % q
    return out


def poly_mul_ring(a, b, q):
    """Product in Z_q[x]/(x^n + 1): fold position n+k onto k with a sign flip."""
    n = len(a)
    full = poly_mul_full(a, b, q)
    out = [0] * n
    for k, c in enumerate(full):
        if k < n:
            out[k] = (out[k] + c) % q
        else:
            out[k - n] = (out[k - n] - c) % q
    return out


def main() -> None:
    q, n = 17, 4
    a = [1, 2, 0, 3]          # 1 + 2x + 3x^3
    b = [4, 0, 1, 0]          # 4 + x^2
    print("a =", a, " b =", b, " q =", q, " n =", n)
    print("a + b            =", poly_add(a, b, q))
    full = poly_mul_full(a, b, q)
    print("full product     =", full, "(length", len(full), ")")
    print("ring product     =", poly_mul_ring(a, b, q), "(length", n, "; x^4 = -1 folded the top terms)")
    x = [0, 1, 0, 0]
    x3 = [0, 0, 0, 1]
    print("x^3 * x          =", poly_mul_ring(x3, x, q), "= -1 mod 17 =", [16, 0, 0, 0])
    print("schoolbook cost  = n^2 =", n * n, "multiplications; for n = 256 that is", 256 * 256)


if __name__ == "__main__":
    main()
