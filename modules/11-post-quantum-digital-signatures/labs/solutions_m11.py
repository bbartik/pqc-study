"""Worked solutions for the exercises in this module's labs.

Each function returns the answer so the tests can check it. Read the lab, try the exercise
yourself, then compare. Run: python3 solutions_m11.py
"""
import pathlib, sys
_MODULES = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lab13_sis_toy as l13
import lab14_toy_lattice_signature as l14
import lab15_hash_based_signatures as l15



def sol_13_1():
    """First 8 columns only. Bound 2 admits 5^8 vectors instead of 3^8, so far more land on 0."""
    A8 = [row[:8] for row in l13.make_matrix()]
    one, _ = l13.short_kernel(A8, 1)
    two, _ = l13.short_kernel(A8, 2)
    return len(one), len(two)


def sol_13_2():
    """Inputs 2^m must exceed outputs q^n = 1024 = 2^10, so m > 10 and the smallest m is 11."""
    m = 1
    while 2 ** m <= l13.Q ** l13.N:
        m += 1
    return m


def sol_13_3():
    """A zero row is no constraint, so only the other row must vanish: more solutions than before."""
    A = l13.make_matrix()
    A0 = [A[0], [0] * len(A[0])]
    with_zero_row, _ = l13.short_kernel(A0, 1)
    original, _ = l13.short_kernel(A, 1)
    return len(original), len(with_zero_row)


def sol_14_1():
    """A bigger beta shrinks both acceptance windows, so more loops are needed."""
    return (l14.predicted_attempts(256, 4, 4, 78, l14.GAMMA1, l14.GAMMA2),
            l14.predicted_attempts(256, 4, 4, 156, l14.GAMMA1, l14.GAMMA2))


def sol_14_2():
    """Without the checks, the signer emits signatures that verify() rejects (z too big, or
    high bits that no longer match). The ones that verify are exactly the ones the checks keep."""
    pk, sk = l14.keygen(b"solution seed")
    ok = 0
    total = 100
    for i in range(total):
        msg = b"msg %d" % i
        c_tilde, z, _ = l14.sign(sk, msg, check_bounds=False, gamma1=250)
        if l14.verify(pk, msg, (c_tilde, z), gamma1=250):
            ok += 1
    return ok / total


def sol_14_3():
    """With gamma = 100000 the mask swamps c*s. The average still points at s, but the error
    per coefficient is about 0.26 * gamma / sqrt(N), so N must reach roughly 7 * 10^10 to round every coefficient correctly."""
    s, guess = l14.leak_demo(gamma=100000, count=5000)
    needed = (0.26 * 100000 / 0.1) ** 2
    return s == guess, needed


def sol_15_1():
    """Raise one digit by one: the checksum falls by one. Check every digit of the example."""
    msg = b"firmware v2.1 image digest"
    d = l15.message_digits(msg)
    bad = 0
    for i in range(l15.LEN1):
        if d[i] == l15.W - 1:
            continue
        e = d[:l15.LEN1]
        e[i] += 1
        csum = sum(l15.W - 1 - x for x in e)
        cd = [(csum >> 8) & 15, (csum >> 4) & 15, csum & 15]
        if all(c >= o for c, o in zip(cd, d[l15.LEN1:])):
            bad += 1  # would be extendable
    return bad


def sol_15_2():
    """W = 4: 64 message digits plus 4 checksum digits, each chain 3 steps long."""
    len1 = 64
    csum_max = len1 * 3
    len2 = 1
    while 4 ** len2 <= csum_max:
        len2 += 1
    length = len1 + len2
    return dict(length=length, sig_bytes=length * 16, max_hashes=length * 3,
                w16_sig_bytes=l15.LEN * 16, w16_max_hashes=l15.LEN * 15)


def sol_15_3():
    """(1 + 17*(1+14) + 63 + 7*(2*24+3)) * 24 = 16,224."""
    return l15.sizes("SLH-DSA-192s")[1]


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("sol_"):
            print(name, "->", fn())
