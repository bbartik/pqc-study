"""Lab 29: A toy Ring-LWE encryption, and the matrix hidden inside a ring element.

EDUCATIONAL AND INSECURE. Standard library only. Tiny ring (n = 8), fixed seed, no NTT,
no compression, no Fujisaki-Okamoto transform. Not ML-KEM. Not for production.
Run: python3 lab29_ring_lwe_toy.py

Learning objectives
  * Write the LWE equations with ONE polynomial in place of a whole matrix: b = a*s + e in R_q.
  * See that multiplying by a ring element is multiplication by a structured (negacyclic) matrix.
  * Encrypt and decrypt a byte, and measure the residual noise against the q/4 threshold.
  * Count the public-key saving over unstructured LWE, and trigger a decryption failure with too much noise.

Mathematical background
  R_q = Z_q[x]/(x^n + 1). Public key (a, b) with a uniform in R_q, secret s and noise e small, b = a*s + e.
  Encrypt a message polynomial m (bit i stored as 0 or round(q/2) in coefficient i):
    u = a*r + e1,   v = b*r + e2 + m          with r, e1, e2 small.
  Decrypt: v - s*u = (e*r + e2 - s*e1) + m. The first three terms are small residual noise.
  Multiplying by a in R_q is linear in the coefficients of the other factor, so it equals a
  matrix: row i holds the coefficients of a * x^i, with the sign flip x^n = -1 when they wrap.
  That is a negacyclic matrix. Ring-LWE is LWE where the matrix has this structure, so n numbers describe
  an n x n matrix. Plain LWE with an unstructured n x n matrix stores n^2 numbers.
  The price: the extra structure is an assumption. Ring-LWE security relies on ideal lattices
  (Lyubashevsky, Peikert, Regev 2010), and ML-KEM uses the module version as a middle ground.

Expected output
  ring R_q = Z_3329[x]/(x^8 + 1)
  a (first row of M): [2245, 311, 1416, 2451, 2481, 1182, 355, 2090]
  matrix M for a has 64 entries but is determined by 8 numbers; row 1: [311, 2245, 1239, 2974, 2147, 848, 878, 1913]
  a*s via ring product equals M*s: True
  message   : [1, 0, 1, 1, 0, 0, 1, 0]
  decrypted : [1, 0, 1, 1, 0, 0, 1, 0] OK
  noise     : [2, 3, -2, -2, 4, -2, -2, -2]  max 4  threshold q/4 = 832
  public key: 16 coefficients (a and b); unstructured LWE with an 8 x 8 matrix needs 72
  n = 256: Ring-LWE a is 256 coefficients, an unstructured 256 x 256 matrix is 65536
  decryption failures when ALL noise is uniform in [-B, B] (200 random messages each):
    B =  2: 0/200 messages decrypt wrongly
    B =  8: 0/200 messages decrypt wrongly
    B = 16: 23/200 messages decrypt wrongly
    B = 32: 197/200 messages decrypt wrongly

Exercises
  1. The residual noise grows like B^2 (it is a sum of products of noise terms). Predict the B at which it reaches q/4 = 832
     and compare with the failure table.
  2. Recompute the negacyclic matrix for n = 4 by hand for a = 1 + 2x + 3x^2 + 4x^3 and check it against negacyclic_matrix.
  3. How many coefficients does a Ring-LWE public key have for n = 256 compared with unstructured LWE of the same dimension?
"""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "06-polynomial-arithmetic" / "labs"))
from lab09_polynomial_arithmetic import poly_add, poly_mul_ring  # noqa: E402

Q, N, ETA = 3329, 8, 2


def small_poly(rng, eta=None):
    eta = ETA if eta is None else eta
    return [(sum(rng.randint(0, 1) for _ in range(eta)) - sum(rng.randint(0, 1) for _ in range(eta))) % Q for _ in range(N)]


def rand_poly(rng):
    return [rng.randrange(Q) for _ in range(N)]


def centered(x):
    x %= Q
    return x - Q if x > Q // 2 else x


def negacyclic_matrix(a, q=Q):
    """Matrix M with M applied to the coefficient vector of s equal to the coefficients of a*s in R_q."""
    n = len(a)
    M = [[0] * n for _ in range(n)]
    for j in range(n):          # column j is a * x^j
        for i in range(n):
            k = i - j
            M[i][j] = a[k] % q if k >= 0 else (-a[k + n]) % q
    return M


def matvec(M, v, q=Q):
    return [sum(x * y for x, y in zip(row, v)) % q for row in M]


def uniform_poly(rng, bound):
    return [rng.randint(-bound, bound) % Q for _ in range(N)]


def keygen(rng, noise=small_poly):
    a, s, e = rand_poly(rng), noise(rng), noise(rng)
    b = poly_add(poly_mul_ring(a, s, Q), e, Q)
    return (a, b), s


def encode(bits):
    return [(Q // 2 + 1) * bit % Q for bit in bits]


def encrypt(pk, bits, rng, noise=small_poly):
    a, b = pk
    r, e1, e2 = noise(rng), noise(rng), noise(rng)
    u = poly_add(poly_mul_ring(a, r, Q), e1, Q)
    v = poly_add(poly_add(poly_mul_ring(b, r, Q), e2, Q), encode(bits), Q)
    return u, v


def decrypt(s, u, v):
    d = [(x - y) % Q for x, y in zip(v, poly_mul_ring(s, u, Q))]
    bits = [1 if abs(centered(c - (Q // 2 + 1))) < abs(centered(c)) else 0 for c in d]
    return bits, d


def main() -> None:
    rng = random.Random(29)
    pk, s = keygen(rng)
    a, b = pk
    M = negacyclic_matrix(a)
    print(f"ring R_q = Z_{Q}[x]/(x^{N} + 1)")
    print("a (first row of M):", a)
    print("matrix M for a has", N * N, "entries but is determined by", N, "numbers; row 1:", M[1])
    print("a*s via ring product equals M*s:", poly_mul_ring(a, s, Q) == matvec(M, s))
    msg = [1, 0, 1, 1, 0, 0, 1, 0]
    u, v = encrypt(pk, msg, rng)
    bits, d = decrypt(s, u, v)
    noise = [centered(x - y) for x, y in zip(d, encode(msg))]
    print("message   :", msg)
    print("decrypted :", bits, "OK" if bits == msg else "FAILED")
    print("noise     :", noise, " max", max(map(abs, noise)), " threshold q/4 =", Q // 4)
    print(f"public key: {2 * N} coefficients (a and b); unstructured LWE with an {N} x {N} matrix needs {N * N + N}")
    print(f"n = 256: Ring-LWE a is 256 coefficients, an unstructured 256 x 256 matrix is {256 * 256}")
    print("decryption failures when ALL noise is uniform in [-B, B] (200 random messages each):")
    for B in (2, 8, 16, 32):
        rr = random.Random(5)
        fails = 0
        for _ in range(200):
            noise = lambda r, B=B: uniform_poly(r, B)
            pk2, s2 = keygen(rr, noise)
            m2 = [rr.randint(0, 1) for _ in range(N)]
            u2, v2 = encrypt(pk2, m2, rr, noise)
            fails += decrypt(s2, u2, v2)[0] != m2
        print(f"  B = {B:>2}: {fails}/200 messages decrypt wrongly")

if __name__ == "__main__":
    main()
