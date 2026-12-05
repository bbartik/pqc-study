"""Lab 10: A toy Module-LWE encryption.

EDUCATIONAL AND INSECURE. Standard library only. Not ML-KEM: no NTT, no
compression, no Fujisaki-Okamoto transform, tiny ring (n = 8), deterministic seed.

Learning objectives
  * See the LWE equations again with polynomials in place of integers.
  * Use COLUMN vectors, as FIPS 203 does: b = As + e, u = A^T r + e1, v = b^T r + e2 + m'.
  * Understand the noise sum e^T r + e2 - s^T e1 and why it must stay below q/4.
  * Encode a whole 8-bit message in one ciphertext (one bit per coefficient).

Mathematical background
  Entries of A, s, e, r are polynomials in R_q = Z_q[x]/(x^n + 1) (lab 9) and the
  matrix has k x k entries (module rank k = 2 here). Ciphertext adds two extra
  small noise terms, e1 (a vector) and e2 (a polynomial). Decryption:
    d = v - s^T u = e^T r + e2 - s^T e1 + encode(m)
  The first three terms are the residual noise. Each message bit is stored at 0 or
  q/2 in one coefficient and recovered by rounding, exactly as in the integer
  example, but 8 times per ciphertext.

Expected output
  ring: n=8, q=3329, module rank k=2, noise eta=2
  message          : [1, 0, 1, 1, 0, 0, 1, 0]
  decrypted        : [1, 0, 1, 1, 0, 0, 1, 0] OK
  residual noise   : [-6, 2, 3, -1, 2, -15, -1, -3]
  max |noise|      : 15   threshold q/4 = 832
  public key size  : 48 coefficients (A and b)
  ciphertext size  : 24 coefficients (u and v)

Exercises
  1. Increase eta (try 8, 16, 32, ... 256). Roughly when does decryption begin to fail?
  2. Change k to 3. What happens to the sizes of A and the ciphertext?
  3. Why does ML-KEM sample small polynomials from a centered binomial distribution?
"""
import random

import pathlib, sys

# Lab 9 lives in the Polynomial Arithmetic module; make it importable when this file is run directly.
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "06-polynomial-arithmetic" / "labs"))
from lab09_polynomial_arithmetic import poly_add, poly_mul_ring

Q, N, K, ETA = 3329, 8, 2, 2


def small_poly(rng, eta=None):
    """Centered binomial: each coefficient is (sum of eta coin flips) - (sum of eta more)."""
    eta = ETA if eta is None else eta
    return [(sum(rng.randint(0, 1) for _ in range(eta)) - sum(rng.randint(0, 1) for _ in range(eta))) % Q
            for _ in range(N)]


def rand_poly(rng):
    return [rng.randrange(Q) for _ in range(N)]


def vec_dot(u, v):
    """Dot product of two vectors of polynomials."""
    acc = [0] * N
    for a, b in zip(u, v):
        acc = poly_add(acc, poly_mul_ring(a, b, Q), Q)
    return acc


def mat_vec(A, v):
    return [vec_dot(row, v) for row in A]


def transpose(A):
    return [list(c) for c in zip(*A)]


def centered(x):
    x %= Q
    return x - Q if x > Q // 2 else x


def keygen(rng):
    A = [[rand_poly(rng) for _ in range(K)] for _ in range(K)]
    s = [small_poly(rng) for _ in range(K)]
    e = [small_poly(rng) for _ in range(K)]
    b = [poly_add(x, y, Q) for x, y in zip(mat_vec(A, s), e)]
    return (A, b), (s, e)


def encode(bits):
    return [(Q // 2 + 1) * bit % Q for bit in bits]       # round(q/2) = 1665


def encrypt(pk, bits, rng):
    A, b = pk
    r = [small_poly(rng) for _ in range(K)]
    e1 = [small_poly(rng) for _ in range(K)]
    e2 = small_poly(rng)
    u = [poly_add(x, y, Q) for x, y in zip(mat_vec(transpose(A), r), e1)]
    v = poly_add(poly_add(vec_dot(b, r), e2, Q), encode(bits), Q)
    return u, v, (r, e1, e2)


def decrypt(sk, u, v):
    s, _ = sk
    d = [(x - y) % Q for x, y in zip(v, vec_dot(s, u))]
    bits = [1 if abs(centered(c - (Q // 2 + 1))) < abs(centered(c)) else 0 for c in d]
    return bits, d


def main() -> None:
    rng = random.Random(2026)
    pk, sk = keygen(rng)
    msg = [1, 0, 1, 1, 0, 0, 1, 0]
    u, v, (r, e1, e2) = encrypt(pk, msg, rng)
    bits, d = decrypt(sk, u, v)
    # residual noise = d - encode(msg), centered
    noise = [centered(x - y) for x, y in zip(d, encode(msg))]
    print(f"ring: n={N}, q={Q}, module rank k={K}, noise eta={ETA}")
    print("message          :", msg)
    print("decrypted        :", bits, "OK" if bits == msg else "FAILED")
    print("residual noise   :", noise)
    print("max |noise|      :", max(abs(x) for x in noise), "  threshold q/4 =", Q // 4)
    print("public key size  :", K * K * N + K * N, "coefficients (A and b)")
    print("ciphertext size  :", K * N + N, "coefficients (u and v)")


if __name__ == "__main__":
    main()
