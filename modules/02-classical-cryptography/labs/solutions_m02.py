"""Worked solutions for the exercises in this module's labs.

Each function returns the answer so the tests can check it. Read the lab, try the exercise
yourself, then compare. Run: python3 solutions_m02.py
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lab19_diffie_hellman as l19
import lab20_textbook_rsa as l20
import lab21_elliptic_curve_toy as l21
import lab22_order_finding_and_shor as l22


def sol_19_1():
    """Any secrets work, because (g^a)^b = (g^b)^a."""
    p, g = 23, 5
    return all(pow(pow(g, a, p), b, p) == pow(pow(g, b, p), a, p) for a in range(1, 22) for b in range(1, 22))


def sol_19_2():
    """The generator is found by find_generator, and brute force averages about p/2 steps."""
    p = 1009
    g = l19.find_generator(p)
    steps = [l19.brute_force_dlog(g, pow(g, a, p), p)[1] for a in range(1, p - 1)]
    return g, sum(steps) / len(steps)


def sol_19_3():
    """Mallory shares one key with Alice and a different key with Bob; Alice and Bob share none."""
    p, g, a, b, m = 23, 5, 6, 15, 9
    ka, kb = pow(pow(g, m, p), a, p), pow(pow(g, m, p), b, p)
    return ka, kb, ka != kb


def sol_20_1():
    pub, d = l20.keygen(101, 113, 3)
    c = l20.encrypt(42, pub)
    return d, c, l20.decrypt(c, d, pub[0])


def sol_20_2():
    return l20.trial_division(1000003 * 1000033)[1]


def sol_22_1():
    return l22.order(2, 21), l22.factor_from_order(2, 21)


def sol_22_2():
    """Order 3 is odd for a = 4 mod 21, so there is no a^(r/2) to take a gcd with."""
    return l22.order(4, 21), l22.factor_from_order(4, 21)


def sol_21_1():
    """7*G = (0, 6), found by repeated chord and tangent steps."""
    return l21.scalar_mult(7, l21.G)


def sol_21_2():
    """With a = 3, b = 2, p = 17 the discriminant 4a^3 + 27b^2 mod 17 is 4*27 + 27*4 = 216 mod 17 = 12: non-zero."""
    return (4 * 3 ** 3 + 27 * 2 ** 2) % 17


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("sol_"):
            print(name, fn())
