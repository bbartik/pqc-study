"""Worked solutions for the exercises in this module's labs.

Each function returns the answer so the tests can check it. Read the lab, try the exercise
yourself, then compare. Run: python3 solutions_m04.py
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lab16_integer_overflow as l16
import lab17_numpy_polynomial_arithmetic as l17
import lab18_limbs_reduction_packing as l18
import numpy as np


def sol_16_1():
    """200 is 0b11001000. Read as signed 8-bit the top bit means -128, so 200 - 256 = -56."""
    return l16.wrap_signed(200, 8)


def sol_16_2():
    """256 * 3328 = 851,968 < 2^20, so 21 signed bits."""
    return l16.safe_width(256 * 3328)


def sol_16_3():
    """182 * 182 = 33,124 > 32,767 but 181 * 181 = 32,761 fits."""
    x = 0
    while l16.fits_signed(x * x, 16):
        x += 1
    return x


def sol_17_1():
    """Worst case all q-1: the sum 2,835,349,504 exceeds 2^31 - 1 = 2,147,483,647, so int32 wraps."""
    w = [l17.Q - 1] * 256
    return l17.poly_mul_numpy(w, w, dtype=np.int32).tolist() == l17.poly_mul_schoolbook(w, w)


def sol_17_2():
    """Centered inputs have magnitude <= 1664, so a 256-term sum is at most 256 * 1664^2."""
    return 256 * 1664 ** 2


def sol_18_1():
    """2048 / 8 = 256 limbs, and a 256 x 256 schoolbook multiply makes 65,536 word products."""
    limbs = 2048 // 8
    return limbs, limbs * limbs


def sol_18_2():
    """Barrett over int16 returns -1664..1664; add q when negative to land in 0..q-1."""
    lo = min(l18.barrett(a) for a in range(-32768, 32768))
    hi = max(l18.barrett(a) for a in range(-32768, 32768))
    return lo, hi


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("sol_"):
            print(name, fn())
