"""Worked solutions for the exercises in this module's labs.

Each function returns the answer so the tests can check it. Read the lab, try the exercise
yourself, then compare. Run: python3 solutions_m10.py
"""
import pathlib, sys
_MODULES = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lab11_mlkem_internals as l11
try:
    import lab12_compare_with_reference as l12
except Exception:  # pragma: no cover
    l12 = None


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
