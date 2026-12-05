"""Worked solutions for the exercises in this module's labs.

Each function returns the answer so the tests can check it. Read the lab, try the exercise
yourself, then compare. Run: python3 solutions_m08.py
"""
import random
import pathlib, sys
_MODULES = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lab10_module_lwe as l10


def sol_10_1(trials=30):
    """Failure rate versus eta. Returns {eta: failures out of trials}. With q = 3329 and this
    tiny module the noise has standard deviation about 2.8 * eta, so failures only start
    around eta = 100 (8 of 30 trials fail at 128, 29 of 30 at 256). Real ML-KEM uses eta of 2 or 3 and still has margin to spare."""
    out = {}
    old = l10.ETA
    try:
        for eta in (8, 64, 128, 256):
            l10.ETA = eta
            fails = 0
            for t in range(trials):
                rng = random.Random(1000 + t)
                pk, sk = l10.keygen(rng)
                msg = [rng.randint(0, 1) for _ in range(l10.N)]
                u, v, _ = l10.encrypt(pk, msg, rng)
                if l10.decrypt(sk, u, v)[0] != msg:
                    fails += 1
            out[eta] = fails
    finally:
        l10.ETA = old
    return out


def sol_10_2():
    """k = 3: A has 9 ring elements and the ciphertext has (k + 1) * n coefficients."""
    old = l10.K
    try:
        l10.K = 3
        rng = random.Random(1)
        (A, b), sk = l10.keygen(rng)
        u, v, _ = l10.encrypt((A, b), [1] * l10.N, rng)
        return len(A) * len(A[0]), len(u) + 1  # entries of A, polynomials in the ciphertext
    finally:
        l10.K = old


def sol_10_3():
    """Small noise keeps the sum e^T r + e2 - s^T e1 below q/4, and a centered binomial is
    easy to sample from random bits and is what the standard specifies."""
    return "small, bounded noise"


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("sol_"):
            print(name, "->", fn())
