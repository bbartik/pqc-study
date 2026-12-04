"""Worked solutions for the exercises in labs 9 to 12. Run: python3 solutions_09_12.py"""
import pathlib, random, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import lab09_polynomial_arithmetic as l9
import lab10_module_lwe as l10
import lab11_mlkem_internals as l11

try:
    import lab12_compare_with_reference as l12
except Exception:  # pragma: no cover
    l12 = None


def sol_9_1():
    """x^3 * x = x^4 = -1 in this ring, i.e. [16, 0, 0, 0] mod 17."""
    return l9.poly_mul_ring([0, 0, 0, 1], [0, 1, 0, 0], 17)


def sol_9_2():
    """Over Z_5, x^2 + 1 = (x - 2)(x + 2), so the ring is a product of two copies of Z_5.
    Products of fields have no nonzero element whose square is 0. Brute force confirms."""
    q, n = 5, 2
    found = []
    for a in range(q):
        for b in range(q):
            if (a, b) != (0, 0) and l9.poly_mul_ring([a, b], [a, b], q) == [0, 0]:
                found.append([a, b])
    return found


def sol_9_3():
    """256 * 256 = 65,536 coefficient multiplications (the NTT needs about 256 * 8 / 2)."""
    return 256 * 256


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


def sol_11_1():
    """du = 6 shrinks the ciphertext to 32 * (6*3 + 4) = 704 bytes but the larger compression
    error makes decapsulation disagree. In the fixed runs here all 20 disagree. Returns (size, mismatches out of 20)."""
    old = l11.PARAMS["ML-KEM-768"]
    l11.PARAMS["ML-KEM-768"] = (3, 2, 2, 6, 4)
    try:
        bad = 0
        size = None
        for t in range(20):
            d, z, m = bytes([t]) * 32, bytes([t + 1]) * 32, bytes([t + 2]) * 32
            ek, dk = l11.keygen_internal(d, z)
            K, c = l11.encaps_internal(ek, m)
            size = len(c)
            if l11.decaps_internal(dk, c) != K:
                bad += 1
        return size, bad
    finally:
        l11.PARAMS["ML-KEM-768"] = old


def sol_11_2():
    """No error: Decaps returns a different, pseudorandom 32-byte secret (implicit rejection)."""
    d, z, m = bytes(range(32)), bytes(range(32, 64)), bytes(range(64, 96))
    ek, dk = l11.keygen_internal(d, z)
    K, c = l11.encaps_internal(ek, m)
    flipped = bytearray(c); flipped[0] ^= 1
    out = l11.decaps_internal(dk, bytes(flipped))
    return len(out) == 32 and out != K


def sol_11_3():
    """Hashing m with H(ek) binds the derived key K and the encryption randomness r to the
    specific encapsulation key, so the same m under a different key gives unrelated outputs."""
    ek1, _ = l11.keygen_internal(bytes(32), bytes(32))
    ek2, _ = l11.keygen_internal(bytes([1]) * 32, bytes(32))
    m = bytes(32)
    return l11.encaps_internal(ek1, m)[0] != l11.encaps_internal(ek2, m)[0]


def sol_12_1():
    """Change one byte of d: both implementations still agree."""
    if l12 is None or l12.ML_KEM_768 is None:
        return None
    d = bytearray(range(32)); d[0] ^= 0xFF
    return all(l12.compare("ML-KEM-768", bytes(d), bytes(range(32, 64)), bytes(range(64, 96))).values())


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("sol_"):
            print(name, "->", fn())
