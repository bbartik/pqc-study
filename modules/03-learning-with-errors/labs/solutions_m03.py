"""Worked solutions for the exercises in this module's labs.

Each function returns the answer so the tests can check it. Read the lab, try the exercise
yourself, then compare. Run: python3 solutions_m03.py
"""
from itertools import product
import pathlib, sys
_MODULES = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lab07_noise_failures as l7
import lab08_bruteforce_weak_lwe as l8
from lwe_edu import DEFAULT_A, DEFAULT_E, DEFAULT_Q, DEFAULT_S, decrypt, dot, encrypt, keygen, max_safe_noise
import lab27_lpn_and_noise_margins as l27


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

def sol_27_1():
    """With tau = 0.25 and n = 8, (1 - tau)^8 = 0.1001, so elimination is right about one time in ten."""
    return round(0.75 ** 8, 4)


def sol_27_2():
    """The expected number of subset guesses is 1 / ((1 - tau)^n * p_nonsingular). Doubling n roughly squares it."""
    return [round(1 / ((1 - 0.125) ** n * l27.p_nonsingular(n)), 1) for n in (8, 14)]


def sol_27_3():
    """PAM2 at sigma = 1 has SER Qf(3). Find the PAM4 sigma with the same SER: 1.5 * Qf(1/sigma) = Qf(3)."""
    target = l27.ser_pam2(1.0)
    lo, hi = 0.01, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if l27.ser_pam4(mid) < target else (lo, mid)
    return round(lo, 3)


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("sol_"):
            print(name, "->", fn())
