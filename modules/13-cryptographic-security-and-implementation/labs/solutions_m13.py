"""Worked solutions for the exercises in this module's labs.

Each function returns the answer so the tests can check it. Read the lab, try the exercise
yourself, then compare. Run: python3 solutions_m13.py
"""
import pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lab23_lll_and_lwe_attack as l23
import lab24_timing_side_channel as l24
import lab25_acvp_known_answer_tests as l25


def sol_23_1():
    """The reduced basis spans the same lattice (same determinant) with shorter, more orthogonal rows."""
    B = [[3, 7], [5, 12]]  # determinant 36 - 35 = 1
    R = l23.lll(B)
    return R, abs(R[0][0] * R[1][1] - R[0][1] * R[1][0]) == 1


def sol_23_3():
    """Success table for n = 4, 6, 8 at bounds 2, 4, 8 (seed 5). The attack gets harder as n grows."""
    out = {}
    for n in (4, 6, 8):
        rng = random.Random(5)
        row = []
        for bound in (2, 4, 8):
            A, b, s, e = l23.make_lwe(n, 14, bound, rng)
            r = l23.lwe_attack(A, b)
            row.append(r is not None and r[0] == s)
        out[n] = row
    return out


def sol_24_1():
    """At most 256 * 16 queries against about 256^16 / 2 for blind guessing."""
    rng = random.Random(1)
    secret = bytes(rng.randrange(256) for _ in range(16))
    guess, q = l24.recover_secret(lambda g: l24.naive_equal(secret, g), 16)
    return guess == secret, q, q <= 256 * 16, 256 ** 16 // 2


def sol_25_1():
    """No error: decaps returns a 32-byte key, but not the original shared key (implicit rejection)."""
    t = next(t for t in l25.load()["decapsulation"] if t["testPassed"] is True)
    h = bytes.fromhex
    good = l25.mk.decaps_internal(h(t["dk"]), h(t["c"]), t["set"])
    c = bytearray(h(t["c"]))
    c[0] ^= 1
    bad = l25.mk.decaps_internal(h(t["dk"]), bytes(c), t["set"])
    return len(bad) == 32, good == h(t["k"]), bad != good


def sol_25_2():
    """The modulus check rejects it: ByteDecode12 would reduce 3329 to 0, so re-encoding would not match."""
    t = next(t for t in l25.load()["encapsulationKeyCheck"] if t["testPassed"] is True)
    ek = bytearray(bytes.fromhex(t["ek"]))
    ek[0], ek[1] = 3329 & 0xFF, (ek[1] & 0xF0) | (3329 >> 8)  # first coefficient = 3329
    return l25.ek_check(bytes.fromhex(t["ek"]), t["set"]), l25.ek_check(bytes(ek), t["set"])


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("sol_"):
            print(name, fn())
