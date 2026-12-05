"""Lab 23: Lattice reduction (LLL) from scratch, and an attack on toy LWE.

EDUCATIONAL ONLY. Standard library only (exact fractions, so it is slow). Tiny parameters.
This breaks only deliberately weak toy instances and says nothing about ML-KEM or ML-DSA
at their real sizes. Not for production. Run: python3 lab23_lll_and_lwe_attack.py

Learning objectives
  * Implement LLL: size reduction, the Lovasz condition, and swaps, with exact arithmetic.
  * See a bad basis of a 2-dimensional lattice become a short, nearly orthogonal one.
  * Turn LWE into a closest-vector problem and solve it with LLL and an embedding row.
  * Observe the attack succeed on small noise and fail as the noise grows: noise is what makes LWE hard.

Mathematical background
  A lattice basis is reduced if its vectors are short and nearly orthogonal. Gram-Schmidt
  gives orthogonal vectors b*_i and coefficients mu(i,j). LLL requires |mu(i,j)| <= 1/2
  (size-reduced) and |b*_i|^2 >= (delta - mu(i,i-1)^2) |b*_(i-1)|^2 with delta = 3/4 (Lovasz).
  If the condition fails, swap b_i and b_(i-1) and repeat. LLL runs in polynomial time but only
  guarantees a basis within an exponential factor of the shortest vector, which is why high
  dimension and enough noise defeat it.
  LWE: b = A s + e (mod q). The vectors A y mod q form a q-ary lattice L. The target b is very
  close to L because e is small. Add the row (b, 1) to a basis of L and reduce: the short vector
  (e, 1) can appear. Then s follows from b - e by linear algebra mod q.
  The lattice dimension here is m + 1 where m is the number of samples. Real ML-KEM has
  dimension in the thousands, with noise chosen so that known reduction algorithms fail.

Expected output
  bad basis      : [[1, 0], [1000, 1]]
  LLL-reduced    : [[1, 0], [0, 1]]  reduced check: True
  hard-looking   : [[201, 37], [38, 7]] -> LLL gives [[1, 0], [0, 1]]
  toy LWE: n = 4, m = 14, q = 97, lattice dimension 15
  noise |e_i| <=  1: |e| =   3.3  secret recovered: True
  noise |e_i| <=  2: |e| =   6.1  secret recovered: True
  noise |e_i| <=  4: |e| =  10.8  secret recovered: True
  noise |e_i| <=  8: |e| =  19.1  secret recovered: True
  noise |e_i| <= 16: |e| =  35.5  secret recovered: False
  noise |e_i| <= 32: |e| =  66.9  secret recovered: False

Exercises
  1. Run lll on a 2-dimensional basis of your own. How does the reduced basis compare with the original?
  2. Add 12 and 24 to NOISE_BOUNDS. At what bound does the attack stop working at this size?
  3. Try n = 4, 6 and 8 with m = 14 and bounds 2, 4, 8. What trend do you see, and why (the lattice's
     shortest vector gets shorter as n grows while the noise stays the same)?
"""
import random
from fractions import Fraction

Q = 97
NOISE_BOUNDS = (1, 2, 4, 8, 16, 32)


def dot(u, v):
    return sum(a * b for a, b in zip(u, v))


def gram_schmidt(B):
    n = len(B)
    mu = [[Fraction(0)] * n for _ in range(n)]
    Bs, norms = [], []
    for i in range(n):
        v = [Fraction(x) for x in B[i]]
        for j in range(i):
            mu[i][j] = dot(B[i], Bs[j]) / norms[j]
            v = [a - mu[i][j] * b for a, b in zip(v, Bs[j])]
        Bs.append(v)
        norms.append(dot(v, v))
    return mu, Bs, norms


def lll(B, delta=Fraction(3, 4)):
    """Return an LLL-reduced copy of the basis B (rows are vectors). Exact arithmetic."""
    B = [list(map(int, row)) for row in B]
    n = len(B)
    mu, Bs, norms = gram_schmidt(B)
    k = 1
    while k < n:
        for j in range(k - 1, -1, -1):
            q = round(mu[k][j])
            if q:
                B[k] = [a - q * b for a, b in zip(B[k], B[j])]
                # Gram-Schmidt vectors do not change; only the coefficients of row k do
                for i in range(j):
                    mu[k][i] -= q * mu[j][i]
                mu[k][j] -= q
        if norms[k] >= (delta - mu[k][k - 1] ** 2) * norms[k - 1]:
            k += 1
        else:
            B[k], B[k - 1] = B[k - 1], B[k]
            mu, Bs, norms = gram_schmidt(B)
            k = max(k - 1, 1)
    return B


def is_lll_reduced(B, delta=Fraction(3, 4)):
    mu, Bs, norms = gram_schmidt(B)
    size = all(abs(mu[i][j]) <= Fraction(1, 2) for i in range(len(B)) for j in range(i))
    lov = all(norms[i] >= (delta - mu[i][i - 1] ** 2) * norms[i - 1] for i in range(1, len(B)))
    return size and lov


def matinv_mod(M, q):
    """Inverse of a square matrix mod prime q by Gauss-Jordan, or None if singular."""
    n = len(M)
    A = [[x % q for x in row] + [1 if i == j else 0 for j in range(n)] for i, row in enumerate(M)]
    for c in range(n):
        piv = next((r for r in range(c, n) if A[r][c]), None)
        if piv is None:
            return None
        A[c], A[piv] = A[piv], A[c]
        inv = pow(A[c][c], -1, q)
        A[c] = [x * inv % q for x in A[c]]
        for r in range(n):
            if r != c and A[r][c]:
                f = A[r][c]
                A[r] = [(x - f * y) % q for x, y in zip(A[r], A[c])]
    return [row[n:] for row in A]


def matvec_mod(M, v, q):
    return [sum(a * b for a, b in zip(row, v)) % q for row in M]


def make_lwe(n, m, bound, rng):
    while True:
        A = [[rng.randrange(Q) for _ in range(n)] for _ in range(m)]
        if matinv_mod(A[:n], Q):
            break
    s = [rng.randrange(Q) for _ in range(n)]
    e = [rng.randint(-bound, bound) for _ in range(m)]
    b = [(x + y) % Q for x, y in zip(matvec_mod(A, s, Q), e)]
    return A, b, s, e


def lwe_attack(A, b):
    """Embedding attack. Returns a secret s with A s + e = b for a short e, or None."""
    m, n = len(A), len(A[0])
    A1inv = matinv_mod(A[:n], Q)
    # q-ary lattice basis for {A y mod q}: (e_i, C[:, i]) and q * e_j on the tail, C = A2 A1^-1
    C = [[sum(A[n + r][t] * A1inv[t][c] for t in range(n)) % Q for c in range(n)] for r in range(m - n)]
    basis = [[1 if j == i else 0 for j in range(n)] + [C[r][i] for r in range(m - n)] + [0] for i in range(n)]
    basis += [[0] * n + [Q if r == j else 0 for r in range(m - n)] + [0] for j in range(m - n)]
    basis.append(list(b) + [1])
    red = lll(basis)
    for row in red:
        for sign in (1, -1):
            if sign * row[-1] == 1:
                e = [sign * x for x in row[:-1]]
                bb = [(x - y) % Q for x, y in zip(b, e)]
                s = matvec_mod(A1inv, bb[:n], Q)
                if matvec_mod(A, s, Q) == bb:
                    return s, e
    return None


def main() -> None:
    bad = [[1, 0], [1000, 1]]   # a long skewed basis of Z^2 (same lattice as the identity)
    print("bad basis      :", bad)
    good = lll(bad)
    print("LLL-reduced    :", good, " reduced check:", is_lll_reduced(good))
    wide = [[201, 37], [38, 7]]  # determinant 201*7 - 37*38 = 1, so this is still Z^2
    print("hard-looking   :", wide, "-> LLL gives", lll(wide))
    rng = random.Random(23)
    n, m = 4, 14
    print(f"toy LWE: n = {n}, m = {m}, q = {Q}, lattice dimension {m + 1}")
    for bound in NOISE_BOUNDS:
        A, b, s, e = make_lwe(n, m, bound, rng)
        res = lwe_attack(A, b)
        ok = res is not None and res[0] == s
        print(f"noise |e_i| <= {bound:>2}: |e| = {sum(x * x for x in e) ** 0.5:5.1f}  secret recovered: {ok}")


if __name__ == "__main__":
    main()
