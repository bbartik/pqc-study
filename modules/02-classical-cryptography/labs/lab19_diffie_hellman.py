"""Lab 19: Diffie-Hellman key exchange and the discrete logarithm, on toy numbers.

EDUCATIONAL AND INSECURE. Standard library only. Tiny parameters, no authentication.
Not for production. Run: python3 lab19_diffie_hellman.py

Learning objectives
  * Run a complete Diffie-Hellman exchange by hand-sized numbers and see both sides agree.
  * Name what an eavesdropper sees and what she must compute (the discrete logarithm).
  * Solve a small discrete log by brute force and by baby-step giant-step, and compare the work.
  * See why key size, not cleverness, is what protects real parameters.

Mathematical background
  Pick a prime p and a generator g. Alice picks a secret a and sends A = g^a mod p.
  Bob picks b and sends B = g^b mod p. Each computes the same value:
  B^a = g^(ab) = A^b (mod p). An eavesdropper sees p, g, A, B. Recovering a from A is the
  discrete logarithm problem (DLP). Brute force tries a = 1, 2, 3, ... and costs about p steps.
  Baby-step giant-step (BSGS) trades memory for time and needs about sqrt(p) steps.
  Neither helps once p has thousands of bits. Shor's algorithm (module 2, chapter 4) solves
  the DLP in polynomial time on a large quantum computer, which is why DH is replaced.
  This exchange is unauthenticated: a man in the middle can substitute both values.

Expected output
  p = 23, g = 5, generator check: True
  Alice secret a = 6  sends A = g^a = 8
  Bob   secret b = 15  sends B = g^b = 19
  Alice computes B^a = 2;  Bob computes A^b = 2
  eavesdropper must solve g^x = A: (6, 7)
  p = 1000003, g = 2, hidden exponent 765431
  brute force found 765431 in 765432 steps; BSGS found 765431 in 1766 steps
  both correct: True
  a 2048-bit p would need about 2^2048 brute-force steps or 2^1024 BSGS steps on a classical machine
  man in the middle: Alice's key = 9 = Mallory-Alice key 9; Bob's key = 10 = Mallory-Bob key 10

Exercises
  1. Change a and b. Check that both sides still agree.
  2. Use p = 1009 and a generator found by find_generator. How many steps does brute force take on average?
  3. Run the exchange with an active attacker who replaces A and B with her own values. Who shares a key with whom?
"""
import math


def find_generator(p: int) -> int:
    """Smallest g whose powers hit every nonzero residue mod prime p."""
    factors = [f for f in range(2, p) if (p - 1) % f == 0 and all(f % d for d in range(2, int(f ** 0.5) + 1))]
    for g in range(2, p):
        if all(pow(g, (p - 1) // f, p) != 1 for f in factors):
            return g
    raise ValueError("no generator")


def brute_force_dlog(g: int, A: int, p: int):
    """Return (exponent, steps)."""
    x, steps = 1, 0
    for a in range(p):
        steps += 1
        if x == A:
            return a, steps
        x = x * g % p
    raise ValueError("no solution")


def bsgs(g: int, A: int, p: int):
    """Baby-step giant-step. Return (exponent, table_size + giant_steps)."""
    m = math.isqrt(p - 1) + 1
    table, x = {}, 1
    for j in range(m):
        table.setdefault(x, j)
        x = x * g % p
    factor = pow(g, -m, p)
    y, steps = A, m
    for i in range(m):
        steps += 1
        if y in table:
            return i * m + table[y], steps
        y = y * factor % p
    raise ValueError("no solution")


def main() -> None:
    p, g, a, b = 23, 5, 6, 15
    A, B = pow(g, a, p), pow(g, b, p)
    print(f"p = {p}, g = {g}, generator check: {find_generator(p) == 5}")
    print(f"Alice secret a = {a}  sends A = g^a = {A}")
    print(f"Bob   secret b = {b}  sends B = g^b = {B}")
    print(f"Alice computes B^a = {pow(B, a, p)};  Bob computes A^b = {pow(A, b, p)}")
    print("eavesdropper must solve g^x = A:", brute_force_dlog(g, A, p))
    p2 = 1000003
    g2 = find_generator(p2)
    a2 = 765431
    A2 = pow(g2, a2, p2)
    e1, s1 = brute_force_dlog(g2, A2, p2)
    e2, s2 = bsgs(g2, A2, p2)
    print(f"p = {p2}, g = {g2}, hidden exponent {a2}")
    print(f"brute force found {e1} in {s1} steps; BSGS found {e2} in {s2} steps")
    print(f"both correct: {pow(g2, e1, p2) == A2 and pow(g2, e2, p2) == A2}")
    print("a 2048-bit p would need about 2^2048 brute-force steps or 2^1024 BSGS steps on a classical machine")
    # man in the middle
    m = 9  # attacker secret
    M = pow(g, m, p)
    print(f"man in the middle: Alice's key = {pow(M, a, p)} = Mallory-Alice key {pow(A, m, p)}; Bob's key = {pow(M, b, p)} = Mallory-Bob key {pow(B, m, p)}")


if __name__ == "__main__":
    main()
