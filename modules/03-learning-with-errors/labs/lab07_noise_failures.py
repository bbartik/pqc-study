"""Lab 7: Noise budget and decryption failures.

EDUCATIONAL AND INSECURE (Regev-style toy, not ML-KEM). Standard library only.

Learning objectives
  * Compute the noise e.r for every r in {0,1}^3.
  * Find the threshold: decryption is correct while |e.r| < q/4.
  * See why real schemes tune noise and compression to push failures below 2^-138.

Mathematical background
  With q = 32 the two bit positions are 0 and 16. A value is decoded as 1 when it
  is nearer to 16 than to 0. A bit flips when the noise e.r reaches q/4 = 8 or
  more in absolute value (the boundary is a tie, treated as a failure here).
  Big errors in e make big e.r. Noise also adds up: more entries of r set to 1
  means more errors summed.

Expected output
  q = 32, threshold q/4 = 8: need |e.r| < 8
  e = [1, -1, 2]
    r=[0, 0, 0]  e.r=  0  ok
    r=[0, 0, 1]  e.r=  2  ok
    r=[0, 1, 0]  e.r= -1  ok
    r=[0, 1, 1]  e.r=  1  ok
    r=[1, 0, 0]  e.r=  1  ok
    r=[1, 0, 1]  e.r=  3  ok
    r=[1, 1, 0]  e.r=  0  ok
    r=[1, 1, 1]  e.r=  2  ok
    failures: 0 of 8
  e = [3, 4, 5]
    r=[0, 0, 0]  e.r=  0  ok
    r=[0, 0, 1]  e.r=  5  ok
    r=[0, 1, 0]  e.r=  4  ok
    r=[0, 1, 1]  e.r=  9  FAIL
    r=[1, 0, 0]  e.r=  3  ok
    r=[1, 0, 1]  e.r=  8  FAIL
    r=[1, 1, 0]  e.r=  7  ok
    r=[1, 1, 1]  e.r= 12  FAIL
    failures: 3 of 8

Exercises
  1. Choose e so that exactly half of the r vectors fail.
  2. For q = 64, what is the largest safe |e.r|?
  3. Real ML-KEM-768 fails with probability about 2^-164.8. Why is "never" a fair summary?
"""
from itertools import product

from lwe_edu import (DEFAULT_A, DEFAULT_E, DEFAULT_Q, DEFAULT_S, decrypt, encrypt, keygen,
                     residual_noise)


def failures(A, s, e, q):
    """Return list of (r, noise, ok) over all r in {0,1}^m for message bit 1."""
    b = keygen(A, s, e, q)
    out = []
    for r in product((0, 1), repeat=len(A[0])):
        u, v = encrypt(A, b, list(r), 1, q)
        _, bit = decrypt(s, u, v, q)
        out.append((r, residual_noise(e, list(r), q), bit == 1))
    return out


def main() -> None:
    A, s, q = DEFAULT_A, DEFAULT_S, DEFAULT_Q
    print(f"q = {q}, threshold q/4 = {q // 4}: need |e.r| < {q // 4}")
    for label, e in (("e = [1, -1, 2]", DEFAULT_E), ("e = [3, 4, 5]", [3, 4, 5])):
        res = failures(A, s, e, q)
        print(label)
        for r, noise, ok in res:
            print(f"  r={list(r)}  e.r={noise:>3}  {'ok' if ok else 'FAIL'}")
        print(f"  failures: {sum(not ok for _, _, ok in res)} of {len(res)}")


if __name__ == "__main__":
    main()
