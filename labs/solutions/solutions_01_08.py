"""Worked solutions for the exercises in labs 1 to 8.

Each function returns the answer so the tests can check it. Read the lab, try the
exercise yourself, then compare. Run: python3 solutions_01_08.py
"""
import pathlib, sys
from itertools import product
from math import gcd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import lab01_modular_arithmetic as l1
import lab02_matrix_vector as l2
import lab03_gaussian_elimination as l3
import lab07_noise_failures as l7
import lab08_bruteforce_weak_lwe as l8
from lwe_edu import (DEFAULT_A, DEFAULT_E, DEFAULT_Q, DEFAULT_S, centered, decrypt, dot, encrypt,
                     keygen, max_safe_noise, residual_noise)


def sol_1_1():
    """-50 mod 32 = 14, because -50 + 2*32 = 14."""
    return l1.reduce_mod(-50)


def sol_1_2():
    """Even numbers (and 0) share a factor with 32, so they have no inverse."""
    return [a for a in range(32) if gcd(a, 32) != 1]


def sol_1_3():
    """3300 and 5 are 34 apart going around a 3329-point circle: 5 + (3329 - 3300) = 34."""
    return l1.circle_distance(3300, 5, 3329)


def sol_2_1():
    """A 3x2 times a 2x4 is 3x4 (inner dimensions match and disappear)."""
    A = [[1, 2], [3, 4], [5, 6]]
    B = [[1, 0, 2, 1], [0, 1, 1, 3]]
    return l2.shape(l2.matmul(A, B))


def sol_2_2():
    """Transposing twice returns the original matrix."""
    A = [[2, 1, 5], [4, 3, 2]]
    return l2.transpose(l2.transpose(A)) == A


def sol_2_3():
    """2x3 times 2x3 fails: inner dimensions 3 and 2 differ."""
    try:
        l2.matmul([[1, 2, 3], [4, 5, 6]], [[1, 2, 3], [4, 5, 6]])
    except ValueError:
        return "shape mismatch"


def sol_3_1():
    """Mod 31 (prime) every nonzero pivot has an inverse, so columns 1 and 2 now work."""
    return l3.solve_mod([[2, 1], [4, 3]], [26 % 31, 18 % 31], 31)


def sol_3_2():
    """Columns 1 and 2 form [[2,1],[4,3]] with determinant 2. Even, so no inverse mod 32: elimination returns None."""
    return l3.solve_mod([[2, 1], [4, 3]], [26, 18], 32)


def sol_5_3():
    """If r is reused, v1 - v2 = (m1 - m2) * q/2, which reveals whether m1 == m2."""
    A, s, e, q = DEFAULT_A, DEFAULT_S, DEFAULT_E, DEFAULT_Q
    b = keygen(A, s, e, q)
    _, v1 = encrypt(A, b, [1, 0, 1], 1, q)
    _, v2 = encrypt(A, b, [1, 0, 1], 0, q)
    return (v1 - v2) % q


def sol_6_2():
    """d - m*q/2 equals e.r (mod q) for every r."""
    A, s, e, q = DEFAULT_A, DEFAULT_S, DEFAULT_E, DEFAULT_Q
    b = keygen(A, s, e, q)
    for r in product((0, 1), repeat=3):
        u, v = encrypt(A, b, list(r), 1, q)
        d, _ = decrypt(s, u, v, q)
        if (d - q // 2) % q != dot(e, list(r)) % q:
            return False
    return True


def sol_7_2():
    """q = 64: safe noise is strictly below 16, so the largest is 15."""
    return max_safe_noise(64)


def sol_7_1():
    """e = [3, 3, 3]: two ones give noise 6 (fine), three ones give 9 >= q/4 = 8, so the first failure needs r with three ones."""
    res = l7.failures(DEFAULT_A, DEFAULT_S, [3, 3, 3], 32)
    return min(sum(r) for r, _, ok in res if not ok)


def sol_8_1():
    """Bound 1 keeps fewer candidates. The true s needs |e_j| <= 1, which e = [1,-1,2] violates,
    so the true secret is excluded: a bound below the real error size loses the answer."""
    b = keygen(DEFAULT_A, DEFAULT_S, DEFAULT_E, 32)
    return l8.brute_force(DEFAULT_A, b, 32, 1)


def sol_8_3():
    """32**20 candidates, about 1.3e30: not feasible."""
    return 32 ** 20


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("sol_"):
            print(name, "->", fn())
