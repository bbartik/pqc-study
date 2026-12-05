"""Lab 21: A toy elliptic curve group, ECDH and its discrete logarithm.

EDUCATIONAL AND INSECURE. Standard library only. Tiny curve, not constant-time.
Not for production. Run: python3 lab21_elliptic_curve_toy.py

Learning objectives
  * Add points on a small curve y^2 = x^3 + a*x + b over a prime field, including doubling.
  * Compute scalar multiples k*P and find the order of a point.
  * Run elliptic-curve Diffie-Hellman and see it has the same shape as lab 19.
  * Solve the elliptic-curve discrete log by brute force on a tiny curve.

Mathematical background
  Points (x, y) satisfying y^2 = x^3 + a*x + b mod p, plus a point at infinity O, form a group.
  To add P and Q draw the line through them, take the third intersection, reflect it in the x axis.
  Doubling uses the tangent. Over a prime field the slope is a ratio, computed with a modular inverse.
  k*P means P added to itself k times; it is computed fast by double-and-add.
  Given P and k*P, finding k is the elliptic-curve discrete logarithm problem (ECDLP).
  The textbook curve y^2 = x^3 + 2x + 2 over F_17 has the point G = (5, 1) of order 19.
  Real curves (P-256, X25519) have about 2^256 points. Shor's algorithm also solves the ECDLP
  in polynomial time on a large quantum computer.

Expected output
  curve y^2 = x^3 + 2x + 2 over F_17; G = (5, 1) on curve: True
  discriminant check 4a^3 + 27b^2 mod p = 4 (non-zero means non-singular)
  k*G for k = 1..7: [(5, 1), (6, 3), (10, 6), (3, 1), (9, 16), (16, 13), (0, 6)]
  order of G: 19
  19*G is the point at infinity: True
  Alice a = 3, A = a*G = (10, 6);  Bob b = 11, B = b*G = (13, 10)
  shared secret: a*B = (9, 1), b*A = (9, 1)
  eavesdropper brute-forces ECDLP on A: 3
  all points on curve: True
  point plus its negative is the point at infinity (None): True

Exercises
  1. Compute 7*G by hand with the chord and tangent rules and check it against scalar_mult.
  2. Change a to 3. Is the curve still non-singular? (Check 4a^3 + 27b^2 != 0 mod p.)
  3. What goes wrong if you add a point to its own negative, and how does the code handle it?
"""
P, A, B = 17, 2, 2
G = (5, 1)
INF = None


def is_on_curve(pt, p=P, a=A, b=B) -> bool:
    if pt is INF:
        return True
    x, y = pt
    return (y * y - (x ** 3 + a * x + b)) % p == 0


def add(p1, p2, p=P, a=A):
    if p1 is INF:
        return p2
    if p2 is INF:
        return p1
    x1, y1 = p1
    x2, y2 = p2
    if x1 == x2 and (y1 + y2) % p == 0:
        return INF
    if p1 == p2:
        s = (3 * x1 * x1 + a) * pow(2 * y1, -1, p) % p
    else:
        s = (y2 - y1) * pow(x2 - x1, -1, p) % p
    x3 = (s * s - x1 - x2) % p
    return (x3, (s * (x1 - x3) - y1) % p)


def scalar_mult(k: int, pt, p=P, a=A):
    if k < 0:
        raise ValueError("k must be non-negative")
    result = INF
    while k:
        if k & 1:
            result = add(result, pt, p, a)
        pt = add(pt, pt, p, a)
        k >>= 1
    return result


def order(pt, p=P, a=A) -> int:
    k, cur = 1, pt
    while cur is not INF:
        cur = add(cur, pt, p, a)
        k += 1
    return k


def brute_force_ecdlp(pt, target, p=P, a=A):
    cur = INF
    for k in range(order(pt, p, a) + 1):
        if cur == target:
            return k
        cur = add(cur, pt, p, a)
    raise ValueError("target not in the subgroup")


def main() -> None:
    print(f"curve y^2 = x^3 + {A}x + {B} over F_{P}; G = {G} on curve: {is_on_curve(G)}")
    print(f"discriminant check 4a^3 + 27b^2 mod p = {(4 * A ** 3 + 27 * B ** 2) % P} (non-zero means non-singular)")
    pts = [G]
    for k in range(2, 8):
        pts.append(scalar_mult(k, G))
    print("k*G for k = 1..7:", pts)
    print("order of G:", order(G))
    print("19*G is the point at infinity:", scalar_mult(19, G) is INF)
    a, b = 3, 11
    Apub, Bpub = scalar_mult(a, G), scalar_mult(b, G)
    print(f"Alice a = {a}, A = a*G = {Apub};  Bob b = {b}, B = b*G = {Bpub}")
    print(f"shared secret: a*B = {scalar_mult(a, Bpub)}, b*A = {scalar_mult(b, Apub)}")
    print("eavesdropper brute-forces ECDLP on A:", brute_force_ecdlp(G, Apub))
    print("all points on curve:", all(is_on_curve(p) for p in pts))
    print("point plus its negative is the point at infinity (None):", add((5, 1), (5, P - 1)) is INF)


if __name__ == "__main__":
    main()
