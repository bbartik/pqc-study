"""Lab 30: The Number Theoretic Transform from scratch, and why ML-KEM's is incomplete.

EDUCATIONAL ONLY. Standard library only. Not constant-time, not the ML-KEM NTT of lab 11
(which stops one layer early). Not for production. Run: python3 lab30_ntt_from_scratch.py

Learning objectives
  * Multiply polynomials by evaluating, multiplying pointwise and interpolating.
  * Find a primitive 2n-th root of unity psi modulo q and use it to build the negacyclic NTT.
  * Check the fast NTT multiplication against schoolbook multiplication in R_q = Z_q[x]/(x^n + 1).
  * Count multiplications for n = 256, and see which primes q allow a complete NTT.

Mathematical background
  x^n + 1 has the n roots psi^(2i+1) for i = 0..n-1 when psi has order 2n. A polynomial is determined
  by its n values at those points, and multiplication of values is pointwise: (a*b)(r) = a(r) * b(r).
  So a*b mod (x^n + 1) is: evaluate a and b at all roots (the NTT), multiply the values, interpolate (the inverse NTT).
  Direct evaluation costs n^2 multiplications. The Cooley-Tukey idea splits a into even and odd
  coefficients and reuses half-size transforms, giving about (n/2) log2(n) multiplications per transform.
  The negacyclic transform is a cyclic NTT (root w = psi^2) applied after multiplying coefficient j by psi^j ("twist").
  A complete transform needs a 2n-th root of unity, so 2n must divide q - 1.
    q = 3329 (ML-KEM):   q - 1 = 2^8 * 13, so only a 256th root exists, not a 512th. ML-KEM stops one layer early.
    q = 12289 (Falcon):  q - 1 = 2^12 * 3, so a 512th root exists.
    q = 8380417 (ML-DSA): q - 1 = 2^13 * 1023, so a 512th root exists.

Expected output
  q = 17, n = 8: psi = 3 has order 2n = 16; psi^n = 16 = -1 mod q
  roots of x^8 + 1 mod 17: [3, 5, 6, 7, 10, 11, 12, 14]  each satisfies r^8 = -1: True
  a      : [1, 2, 3, 4, 5, 6, 7, 8]
  b      : [8, 7, 6, 5, 4, 3, 2, 1]
  NTT(a) : [5, 9, 13, 5, 0, 11, 8, 8]
  direct evaluation of a at the roots agrees (order differs): True
  a*b by NTT       : [10, 9, 12, 0, 5, 8, 7, 0]
  a*b schoolbook   : [10, 9, 12, 0, 5, 8, 7, 0]
  agree: True  inverse recovers a: True
  q = 12289, n = 256: psi = 3400, NTT product matches schoolbook: True; NTT multiplications = 4352, schoolbook = 65536
  q = 7681, n = 256: psi = 4055, NTT product matches schoolbook: True; NTT multiplications = 4352, schoolbook = 65536
  ML-KEM  q = 3329: 2-adic part of q - 1 is 2^8; 512th root of unity exists: False
  Falcon  q = 12289: 2-adic part of q - 1 is 2^12; 512th root of unity exists: True
  ML-DSA  q = 8380417: 2-adic part of q - 1 is 2^13; 512th root of unity exists: True
  rejected: no 2n-th root of unity: 2n = 512 does not divide q - 1 = 3328
  ML-KEM instead has a 256th root of unity (zeta = 17): x^256 + 1 splits into 128 factors x^2 - zeta^k, not 256 linear ones
  check: 17^128 mod 3329 = 3328 = -1, so 17 has order 256: True

Exercises
  1. Replace q = 17, n = 8 by q = 97, n = 8. Which psi does find_psi return, and does the multiplication still match?
  2. Time poly_mul_ntt against poly_mul_schoolbook for n = 256, q = 12289 with time.perf_counter. What is the ratio, and does it match the multiplication counts?
  3. Why can ML-KEM, with q = 3329, not use find_psi(3329, 256)? What does it do instead?
"""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "06-polynomial-arithmetic" / "labs"))
from lab09_polynomial_arithmetic import poly_mul_ring  # noqa: E402


class Counter:
    mults = 0


def find_psi(q: int, n: int) -> int:
    """Smallest primitive 2n-th root of unity mod prime q (n a power of two)."""
    if (q - 1) % (2 * n):
        raise ValueError(f"no 2n-th root of unity: 2n = {2 * n} does not divide q - 1 = {q - 1}")
    for g in range(2, q):
        psi = pow(g, (q - 1) // (2 * n), q)
        if pow(psi, n, q) == q - 1:
            return psi
    raise ValueError("no root found")


def ntt_cyclic(a, w, q, counter=Counter):
    """Recursive radix-2 cyclic NTT: a_hat[k] = sum a[j] w^(jk). len(a) is a power of two."""
    n = len(a)
    if n == 1:
        return a[:]
    even = ntt_cyclic(a[0::2], w * w % q, q, counter)
    odd = ntt_cyclic(a[1::2], w * w % q, q, counter)
    out = [0] * n
    t = 1
    for k in range(n // 2):
        x, y = even[k], odd[k] * t % q
        counter.mults += 1
        out[k], out[k + n // 2] = (x + y) % q, (x - y) % q
        t = t * w % q
    return out


def ntt(a, q, psi, counter=Counter):
    n = len(a)
    twisted = [a[j] * pow(psi, j, q) % q for j in range(n)]
    counter.mults += n
    return ntt_cyclic(twisted, psi * psi % q, q, counter)


def intt(A, q, psi, counter=Counter):
    n = len(A)
    w_inv = pow(psi * psi % q, -1, q)
    a = ntt_cyclic(A, w_inv, q, counter)
    n_inv, psi_inv = pow(n, -1, q), pow(psi, -1, q)
    counter.mults += 2 * n
    return [a[j] * n_inv % q * pow(psi_inv, j, q) % q for j in range(n)]


def poly_mul_ntt(a, b, q, psi, counter=Counter):
    A, B = ntt(a, q, psi, counter), ntt(b, q, psi, counter)
    counter.mults += len(a)
    return intt([x * y % q for x, y in zip(A, B)], q, psi, counter)


def poly_mul_schoolbook_count(n):
    return n * n


def two_adic(q):
    """Largest power of two dividing q - 1, as an exponent."""
    e, m = 0, q - 1
    while m % 2 == 0:
        m //= 2
        e += 1
    return e


def main() -> None:
    q, n = 17, 8
    psi = find_psi(q, n)
    roots = [pow(psi, 2 * i + 1, q) for i in range(n)]
    print(f"q = {q}, n = {n}: psi = {psi} has order 2n = {2 * n}; psi^n = {pow(psi, n, q)} = -1 mod q")
    print("roots of x^8 + 1 mod 17:", sorted(roots), " each satisfies r^8 = -1:", all(pow(r, n, q) == q - 1 for r in roots))
    a = [1, 2, 3, 4, 5, 6, 7, 8]
    b = [8, 7, 6, 5, 4, 3, 2, 1]
    print("a      :", a)
    print("b      :", b)
    A = ntt(a, q, psi)
    print("NTT(a) :", A)
    print("direct evaluation of a at the roots agrees (order differs):", sorted(A) == sorted(sum(c * pow(r, j, q) for j, c in enumerate(a)) % q for r in roots))
    prod = poly_mul_ntt(a, b, q, psi)
    print("a*b by NTT       :", prod)
    print("a*b schoolbook   :", poly_mul_ring(a, b, q))
    print("agree:", prod == poly_mul_ring(a, b, q), " inverse recovers a:", intt(A, q, psi) == a)
    for qq, nn in ((12289, 256), (7681, 256)):
        pp = find_psi(qq, nn)
        Counter.mults = 0
        rng = random.Random(30)
        x = [rng.randrange(qq) for _ in range(nn)]
        y = [rng.randrange(qq) for _ in range(nn)]
        ok = poly_mul_ntt(x, y, qq, pp) == poly_mul_ring(x, y, qq)
        print(f"q = {qq}, n = {nn}: psi = {pp}, NTT product matches schoolbook: {ok}; NTT multiplications = {Counter.mults}, schoolbook = {nn * nn}")
    for name, qq in (("ML-KEM", 3329), ("Falcon", 12289), ("ML-DSA", 8380417)):
        e = two_adic(qq)
        print(f"{name:<7} q = {qq}: 2-adic part of q - 1 is 2^{e}; 512th root of unity exists: {e >= 9}")
    try:
        find_psi(3329, 256)
    except ValueError as err:
        print("rejected:", err)
    print("ML-KEM instead has a 256th root of unity (zeta = 17): x^256 + 1 splits into 128 factors x^2 - zeta^k, not 256 linear ones")
    print(f"check: 17^128 mod 3329 = {pow(17, 128, 3329)} = -1, so 17 has order 256: {pow(17, 256, 3329) == 1}")


if __name__ == "__main__":
    main()
