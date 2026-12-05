"""Lab 20: Textbook RSA on toy numbers, and why it is not RSA as deployed.

EDUCATIONAL AND INSECURE. Standard library only. Tiny keys, no padding.
Not for production. Run: python3 lab20_textbook_rsa.py

Learning objectives
  * Generate an RSA key pair from two small primes and encrypt and decrypt a number.
  * See that the private key follows from the factors of n, so factoring breaks RSA.
  * Break a toy modulus by trial division and by Pollard's rho, and see the cost grow with size.
  * Show two failures of unpadded RSA: determinism and malleability.

Mathematical background
  Choose primes p, q. n = p*q and phi = (p-1)(q-1). Pick e coprime to phi and d = e^(-1) mod phi.
  Public key (n, e), private key d. Encrypt c = m^e mod n. Decrypt m = c^d mod n, because
  e*d = 1 + k*phi and Euler's theorem gives m^(e*d) = m mod n.
  Anyone who factors n gets phi and then d. The best classical factoring methods are
  sub-exponential, not polynomial, so 2048-bit moduli are out of reach; Shor's algorithm
  factors in polynomial time on a large quantum computer.
  Textbook RSA has no randomness, so equal messages give equal ciphertexts, and it is
  malleable: c * s^e mod n decrypts to m * s. Real RSA uses padding such as OAEP (RFC 8017).

Expected output
  p = 61, q = 53, n = 3233, phi = 3120, e = 17, d = 2753
  message 65 -> ciphertext 2790 -> decrypted 65
  same message again -> 2790 (deterministic, so repeats are visible)
  malleability: c * 2^e decrypts to 130 = 65 * 2 mod n = 130
  n = 100160063: trial division found 10007 after 5004 tries; Pollard rho found 10007 after 40 iterations
  n = 1000036000099: trial division found 1000003 after 500002 tries; Pollard rho found 1000033 after 478 iterations
  from the factor 53 we recover phi = 3120 and d = 2753
  rejected: message must be in 0..n-1

Exercises
  1. Pick p = 101, q = 113 and e = 3 (check gcd(e, phi) = 1). Compute d, encrypt 42 and decrypt it.
  2. Use trial_division on a product of two 7-digit primes. How many divisions does it take?
  3. Why does malleability matter for a protocol that decrypts a session key sent by a client?
"""
import math


def keygen(p: int, q: int, e: int):
    phi = (p - 1) * (q - 1)
    if math.gcd(e, phi) != 1:
        raise ValueError("e must be coprime to phi")
    return (p * q, e), pow(e, -1, phi)


def encrypt(m: int, pub) -> int:
    n, e = pub
    if not 0 <= m < n:
        raise ValueError("message must be in 0..n-1")
    return pow(m, e, n)


def decrypt(c: int, d: int, n: int) -> int:
    return pow(c, d, n)


def trial_division(n: int):
    """Return (factor, divisions tried)."""
    tries = 0
    f = 2
    while f * f <= n:
        tries += 1
        if n % f == 0:
            return f, tries
        f += 1 if f == 2 else 2
    return n, tries


def pollard_rho(n: int):
    """Return (factor, iterations)."""
    if n % 2 == 0:
        return 2, 0
    for c in range(1, 20):
        x = y = 2
        d, it = 1, 0
        while d == 1:
            x = (x * x + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            d = math.gcd(abs(x - y), n)
            it += 1
        if d != n:
            return d, it
    raise ValueError("no factor found")


def main() -> None:
    pub, d = keygen(61, 53, 17)
    n, e = pub
    print(f"p = 61, q = 53, n = {n}, phi = {60 * 52}, e = {e}, d = {d}")
    m = 65
    c = encrypt(m, pub)
    print(f"message {m} -> ciphertext {c} -> decrypted {decrypt(c, d, n)}")
    print(f"same message again -> {encrypt(m, pub)} (deterministic, so repeats are visible)")
    s = 2
    c2 = c * pow(s, e, n) % n
    print(f"malleability: c * {s}^e decrypts to {decrypt(c2, d, n)} = {m} * {s} mod n = {m * s % n}")
    for p, q in ((10007, 10009), (1000003, 1000033)):
        N = p * q
        f1, t1 = trial_division(N)
        f2, t2 = pollard_rho(N)
        print(f"n = {N}: trial division found {f1} after {t1} tries; Pollard rho found {f2} after {t2} iterations")
    pf, _ = trial_division(n)
    phi_rec = (pf - 1) * (n // pf - 1)
    print(f"from the factor {pf} we recover phi = {phi_rec} and d = {pow(e, -1, phi_rec)}")
    try:
        encrypt(n, pub)
    except ValueError as err:
        print("rejected:", err)


if __name__ == "__main__":
    main()
