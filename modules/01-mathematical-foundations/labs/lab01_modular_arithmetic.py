"""Lab 1: Modular arithmetic.

EDUCATIONAL ONLY. Standard library only. Run: python3 lab01_modular_arithmetic.py

Learning objectives
  * Reduce any integer, including negatives, into the range 0..q-1.
  * Explain wraparound with a clock or circle.
  * Convert between the 0..q-1 and the centered (-q/2, q/2] representations.
  * Compute a modular inverse and know when none exists.
  * Measure distance on the circle, the operation LWE decryption relies on.

Mathematical background
  a mod q is the remainder of a divided by q, always taken in 0..q-1. Python's
  % operator already does this for negative numbers: -3 % 32 == 29. Many
  languages (C, Java) return -3 instead, so check before porting.
  Think of q points on a circle. Adding q walks once around and lands where you
  started. The centered form picks the representative nearest zero, which makes
  "small" numbers (noise) look small whether they are 3 or 29 on the circle.
  An inverse of a mod q exists only if gcd(a, q) == 1.

Expected output
  q = 32
     7 mod 32 =  7   centered =   7
    32 mod 32 =  0   centered =   0
    39 mod 32 =  7   centered =   7
    -3 mod 32 = 29   centered =  -3
   -45 mod 32 = 19   centered = -13
   100 mod 32 =  4   centered =   4
  distance(3, 29) = 6 (wraps around, not 26)
  inverse of 3 mod 32: 11
  inverse of 5 mod 32: 13
  inverse of 13 mod 32: 5
  inverse of 16 mod 32: none (gcd != 1)
  check 5 * inverse(5) mod 32 = 1

Exercises
  1. What is -50 mod 32? Predict, then check with the code.
  2. Which numbers in 0..31 have no inverse mod 32? Why?
  3. On a circle of 3329 points, what is the distance between 3300 and 5?
"""
from math import gcd

Q = 32


def reduce_mod(a: int, q: int = Q) -> int:
    """Return a mod q in 0..q-1 (works for negative a)."""
    return a % q


def centered(a: int, q: int = Q) -> int:
    """Return the representative of a mod q in -q/2 < x <= q/2."""
    a %= q
    return a - q if a > q // 2 else a


def circle_distance(x: int, y: int, q: int = Q) -> int:
    """Shortest way around a circle of q points between x and y."""
    d = (x - y) % q
    return min(d, q - d)


def inverse(a: int, q: int = Q):
    """Modular inverse of a mod q, or None if gcd(a, q) != 1."""
    if gcd(a, q) != 1:
        return None
    return pow(a, -1, q)


def main() -> None:
    print("q =", Q)
    for a in (7, 32, 39, -3, -45, 100):
        print(f"{a:>4} mod {Q} = {reduce_mod(a):>2}   centered = {centered(a):>3}")
    print("distance(3, 29) =", circle_distance(3, 29), "(wraps around, not 26)")
    for a in (3, 5, 13, 16):
        inv = inverse(a)
        print(f"inverse of {a} mod {Q}:", inv if inv is not None else "none (gcd != 1)")
    print("check 5 * inverse(5) mod 32 =", (5 * inverse(5)) % Q)


if __name__ == "__main__":
    main()
