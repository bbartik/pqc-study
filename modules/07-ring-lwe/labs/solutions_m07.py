"""Worked solutions for the exercises in this module's labs.

Each function returns the answer so the tests can check it. Read the lab, try the exercise
yourself, then compare. Run: python3 solutions_m07.py
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lab29_ring_lwe_toy as l29


def sol_29_1():
    """Residual noise is about 4 B^2 / 3 in standard deviation; it reaches q/4 = 832 near B = 14 to 15, between the failing 16 and the safe 8."""
    return [round(4 * B * B / 3) for B in (2, 8, 16, 32)]


def sol_29_2():
    """The matrix for a = 1 + 2x + 3x^2 + 4x^3 has first column (1,2,3,4); wrapped entries are negated."""
    return l29.negacyclic_matrix([1, 2, 3, 4], 3329)


def sol_29_3():
    return 256, 256 * 256


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("sol_"):
            print(name, "->", fn())
