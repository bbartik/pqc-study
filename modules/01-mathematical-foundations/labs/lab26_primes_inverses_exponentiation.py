"""Lab 26: Primes, the extended Euclidean algorithm, and fast modular exponentiation.

EDUCATIONAL ONLY. Standard library only. Not constant-time, not for production.
Run: python3 lab26_primes_inverses_exponentiation.py

Learning objectives
  * Find primes with a sieve and test primality by trial division.
  * Compute gcd and a modular inverse with the extended Euclidean algorithm, by hand-sized steps.
  * Compute a^e mod q with square-and-multiply and count the multiplications.
  * See Fermat's little theorem (a^(q-1) = 1 mod q) and why q = 3329 is a prime that suits ML-KEM.

Mathematical background
  The extended Euclidean algorithm finds x, y with a*x + b*y = gcd(a, b). When gcd(a, q) = 1,
  reducing mod q gives a*x = 1 (mod q), so x is the inverse of a. It works for any modulus, prime or not.
  Square-and-multiply writes e in binary and squares repeatedly: about log2(e) squarings plus one
  multiplication per 1 bit, instead of e - 1 multiplications.
  If q is prime and q does not divide a, a^(q-1) = 1 (mod q) (Fermat). So a^(q-2) is the inverse of a.
  q = 3329 is prime, and 3329 - 1 = 3328 = 2^8 * 13, which is why a 256th root of unity exists
  (module 9). A prime modulus also makes every nonzero element invertible, so division is always possible.

Expected output
  primes below 60: [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59]
  3329 prime: True   3328 = 2^8 * 13 -> True
  Euclid on (3329, 17):
    3329 = 195 * 17 + 14
    17 = 1 * 14 + 3
    14 = 4 * 3 + 2
    3 = 1 * 2 + 1
    2 = 2 * 1 + 0
  17 * 1175 + 3329 * -6 = 1  ->  17^-1 mod 3329 = 1175  check: 1
  rejected: 6 has no inverse mod 9 (gcd = 3)
  inverse of 6 mod 35: 6
  3^1000 mod 3329 = 391 using 16 multiplications (naive: 999); matches pow: True
  Fermat: 7^3328 mod 3329 = 1 ; inverse of 7 as 7^3327: 2378 = 2378
  Fermat liar: 4^(15-1) mod 15 = 1 although 15 is not prime

Exercises
  1. Find the inverse of 17 modulo 3329 by hand with the extended Euclidean steps printed by ext_gcd_steps.
  2. Compute 3^1000 mod 3329 with fast_pow and count the multiplications. Compare with 999.
  3. Find a composite number n and an a coprime to n with a^(n-1) = 1 mod n (a Fermat liar). Why does this make Fermat a poor primality proof?
"""


def sieve(limit: int):
    flags = [True] * (limit + 1)
    flags[0:2] = [False, False]
    for i in range(2, int(limit ** 0.5) + 1):
        if flags[i]:
            for j in range(i * i, limit + 1, i):
                flags[j] = False
    return [i for i, f in enumerate(flags) if f]


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    f = 2
    while f * f <= n:
        if n % f == 0:
            return False
        f += 1
    return True


def ext_gcd(a: int, b: int):
    """Return (g, x, y) with a*x + b*y = g = gcd(a, b)."""
    if b == 0:
        return a, 1, 0
    g, x, y = ext_gcd(b, a % b)
    return g, y, x - (a // b) * y


def ext_gcd_steps(a: int, b: int):
    """Return the list of (a, b, quotient, remainder) rows of the Euclidean algorithm."""
    rows = []
    while b:
        rows.append((a, b, a // b, a % b))
        a, b = b, a % b
    return rows


def inverse(a: int, q: int) -> int:
    g, x, _ = ext_gcd(a % q, q)
    if g != 1:
        raise ValueError(f"{a} has no inverse mod {q} (gcd = {g})")
    return x % q


def fast_pow(a: int, e: int, q: int):
    """Return (a^e mod q, multiplications used)."""
    if e < 0:
        raise ValueError("e must be non-negative")
    result, base, mults = 1, a % q, 0
    while e:
        if e & 1:
            result = result * base % q
            mults += 1
        base = base * base % q
        mults += 1
        e >>= 1
    return result, mults


def main() -> None:
    ps = sieve(60)
    print("primes below 60:", ps)
    print("3329 prime:", is_prime(3329), "  3328 =", "2^8 * 13", "->", 2 ** 8 * 13 == 3328)
    print("Euclid on (3329, 17):")
    for a, b, q_, r in ext_gcd_steps(3329, 17):
        print(f"  {a} = {q_} * {b} + {r}")
    g, x, y = ext_gcd(17, 3329)
    print(f"17 * {x} + 3329 * {y} = {g}  ->  17^-1 mod 3329 = {inverse(17, 3329)}  check: {17 * inverse(17, 3329) % 3329}")
    try:
        inverse(6, 9)
    except ValueError as e:
        print("rejected:", e)
    print("inverse of 6 mod 35:", inverse(6, 35))
    v, m = fast_pow(3, 1000, 3329)
    print(f"3^1000 mod 3329 = {v} using {m} multiplications (naive: 999); matches pow: {v == pow(3, 1000, 3329)}")
    print("Fermat: 7^3328 mod 3329 =", fast_pow(7, 3328, 3329)[0], "; inverse of 7 as 7^3327:", fast_pow(7, 3327, 3329)[0], "=", inverse(7, 3329))
    print("Fermat liar: 4^(15-1) mod 15 =", pow(4, 14, 15), "although 15 is not prime")


if __name__ == "__main__":
    main()
