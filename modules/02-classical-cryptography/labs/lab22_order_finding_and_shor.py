"""Lab 22: Order finding, the part of Shor's algorithm a quantum computer speeds up.

EDUCATIONAL ONLY. Standard library only. This is a CLASSICAL simulation of the number theory;
it contains no quantum computation. Not for production. Run: python3 lab22_order_finding_and_shor.py

Learning objectives
  * Define the order r of a modulo N, the smallest r > 0 with a^r = 1 (mod N).
  * Turn a known order into a factor of N with two gcd computations.
  * See that finding r is the hard step classically, and the step Shor's quantum routine solves.
  * Connect factoring and the discrete logarithm to the same period-finding idea.

Mathematical background
  Pick a coprime to N. The sequence a^1, a^2, ... mod N repeats with period r, the order.
  If r is even and a^(r/2) is not -1 mod N, then (a^(r/2) - 1)(a^(r/2) + 1) = 0 mod N while
  neither factor is 0, so gcd(a^(r/2) - 1, N) and gcd(a^(r/2) + 1, N) are nontrivial factors.
  Example: N = 15, a = 7: powers 7, 4, 13, 1 give r = 4, a^2 = 4, gcd(3, 15) = 3, gcd(5, 15) = 5.
  Classically, finding r needs about N steps by listing powers. A quantum computer running
  Shor's algorithm finds r in time polynomial in the number of bits of N, using the quantum
  Fourier transform to read off the period of a superposition. Everything else here is
  ordinary classical arithmetic. The same period-finding idea solves the discrete logarithm.

Expected output
  powers of 7 mod 15: [7, 4, 13, 1, 7, 4, 13, 1]
  order of 7 mod 15 = 4
  factor_from_order(7, 15) = (3, 5)
  a =  2: order 4, factors (3, 5)
  a =  4: order 2, factors (3, 5)
  a =  7: order 4, factors (3, 5)
  a =  8: order 4, factors (3, 5)
  a = 11: order 2, factors (5, 3)
  a = 13: order 4, factors (3, 5)
  a = 14: order 2, factors None
  N = 3233: a = 2, order 780, factors None
  N = 3233: a = 3, order 260, factors (61, 53)
  N = 3233: a = 5, order 780, factors (61, 53)
  rejected: a must be coprime to n
  N = 100160063: order found by listing powers = 25035012 (25035012 multiplications); a 2048-bit N would need about 2^2048

Exercises
  1. Factor N = 21 with a = 2. What is the order? Does the method work for every a?
  2. For N = 21 find an a whose order is odd, and say why the method fails there.
  3. How many steps does order() take as N grows? Time N = 10007 * 10009.
"""
import math


def order(a: int, n: int) -> int:
    if math.gcd(a, n) != 1:
        raise ValueError("a must be coprime to n")
    x, r = a % n, 1
    while x != 1:
        x = x * a % n
        r += 1
    return r


def factor_from_order(a: int, n: int):
    """Return (p, q) or None when this a does not work."""
    r = order(a, n)
    if r % 2:
        return None
    h = pow(a, r // 2, n)
    if h == n - 1:
        return None
    p = math.gcd(h - 1, n)
    q = math.gcd(h + 1, n)
    if p in (1, n) or q in (1, n):
        return None
    return p, q


def main() -> None:
    n, a = 15, 7
    print(f"powers of {a} mod {n}:", [pow(a, k, n) for k in range(1, 9)])
    print(f"order of {a} mod {n} =", order(a, n))
    print(f"factor_from_order({a}, {n}) =", factor_from_order(a, n))
    for a in (2, 4, 7, 8, 11, 13, 14):
        print(f"a = {a:>2}: order {order(a, 15)}, factors {factor_from_order(a, 15)}")
    n = 3233
    for a in (2, 3, 5):
        print(f"N = {n}: a = {a}, order {order(a, n)}, factors {factor_from_order(a, n)}")
    try:
        order(5, 15)
    except ValueError as e:
        print("rejected:", e)
    big = 10007 * 10009
    a = 3
    print(f"N = {big}: order found by listing powers = {order(a, big)} ({order(a, big)} multiplications); a 2048-bit N would need about 2^2048")


if __name__ == "__main__":
    main()
