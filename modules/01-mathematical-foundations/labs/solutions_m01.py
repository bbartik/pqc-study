"""Worked solutions for the exercises in this module's labs.

Each function returns the answer so the tests can check it. Read the lab, try the exercise
yourself, then compare. Run: python3 solutions_m01.py
"""
from math import gcd
import pathlib, sys
_MODULES = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lab01_modular_arithmetic as l1
import lab02_matrix_vector as l2
import lab03_gaussian_elimination as l3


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


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("sol_"):
            print(name, "->", fn())
