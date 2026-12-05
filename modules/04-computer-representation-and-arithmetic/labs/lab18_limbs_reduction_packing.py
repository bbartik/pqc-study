"""Lab 18: Big-integer limbs, Barrett and Montgomery reduction, and bit packing.

EDUCATIONAL ONLY. Standard library only. Not constant-time, not for production.
Run: python3 lab18_limbs_reduction_packing.py

Learning objectives
  * Multiply two large integers limb by limb with carries, as RSA code must, and verify against Python.
  * Contrast that with LWE, where every coefficient is one small word and no carries cross words.
  * Implement Barrett and Montgomery reduction for q = 3329 and check them over a whole input range.
  * Pack 12-bit coefficients into bytes (ML-KEM ByteEncode12) and unpack them, rejecting bad input.

Mathematical background
  A 2048-bit RSA modulus does not fit a machine word, so it is stored as limbs: base-2^32 digits.
  Multiplying two k-limb numbers takes k^2 word products plus carry propagation.
  An ML-KEM coefficient is below q = 3329 < 2^12, so it fits a 16-bit word and operations
  never carry across words; the cost moves to reducing mod q after each multiplication.
  Division is slow and its time can depend on the data, so implementations avoid it.
  Barrett: with v = round(2^26 / q) = 20159, t = a - ((v * a + 2^25) >> 26) * q is congruent to a mod q
  and lies in a small centered range, found by the lab, with no division by q.
  Montgomery: with R = 2^16 and q' = -q^(-1) mod R, REDC(T) = (T + ((T * q') mod R) * q) / R equals T * R^(-1) mod q.
  ByteEncode12 writes each coefficient in 12 bits, little-endian, so 256 coefficients take 256 * 12 / 8 = 384 bytes.

Expected output
  2048-bit multiply: 64 limbs each, 4096 word products, matches Python: True
  256 coefficient products (one per pair in a schoolbook row): 1 word each, no carries across words
  Barrett constant v = 20159;  Montgomery R = 2^16, q' = 3327
  Barrett over every int16 input: result range -1664..1664, wrong residues: 0
  Montgomery REDC: result * R == T (mod q) for every T tested, failures: 0
  REDC(5 * R mod q * 7 * R mod q) = 79; 35 * R mod q = 79
  packed 256 coefficients into 384 bytes; round trip ok: True
  ML-KEM-768 public key = 3 * 384 + 32 = 1184 bytes
  rejected: [4096, 0] -> coefficient does not fit in 12 bits
  rejected: [1, 2, 3] -> need an even number of coefficients

Exercises
  1. Change the limb size to 8 bits. How many limbs does a 2048-bit number need, and how many word products?
  2. The lab prints the range Barrett returns for int16 input. Add one conditional addition of q so the
     result is always in 0..q-1. Why must that step avoid a data-dependent branch in real code?
  3. Pack coefficients with a value of 4096 or more. What does pack12 do, and what should a decoder do?
"""
import random

Q = 3329
LIMB_BITS = 32
BASE = 1 << LIMB_BITS


def to_limbs(x: int, k: int):
    return [(x >> (LIMB_BITS * i)) & (BASE - 1) for i in range(k)]


def from_limbs(limbs):
    return sum(l << (LIMB_BITS * i) for i, l in enumerate(limbs))


def limb_mul(a, b):
    """Schoolbook multiply of two limb lists. Returns (limbs, word_products)."""
    out = [0] * (len(a) + len(b))
    products = 0
    for i, ai in enumerate(a):
        carry = 0
        for j, bj in enumerate(b):
            t = out[i + j] + ai * bj + carry
            products += 1
            out[i + j] = t & (BASE - 1)
            carry = t >> LIMB_BITS
        out[i + len(b)] += carry
    return out, products


V = round((1 << 26) / Q)  # 20159


def barrett(a: int) -> int:
    t = a - ((V * a + (1 << 25)) >> 26) * Q
    return t


def _egcd_inv(a: int, m: int) -> int:
    return pow(a, -1, m)


R_BITS = 16
R = 1 << R_BITS
QPRIME = (-_egcd_inv(Q, R)) % R  # -q^(-1) mod R


def montgomery_reduce(T: int) -> int:
    m = ((T % R) * QPRIME) % R
    t = (T + m * Q) // R
    return t


def pack12(coeffs):
    if any(not 0 <= c < 4096 for c in coeffs):
        raise ValueError("coefficient does not fit in 12 bits")
    if len(coeffs) % 2:
        raise ValueError("need an even number of coefficients")
    out = bytearray()
    for i in range(0, len(coeffs), 2):
        x = coeffs[i] | (coeffs[i + 1] << 12)
        out += x.to_bytes(3, "little")
    return bytes(out)


def unpack12(data: bytes):
    if len(data) % 3:
        raise ValueError("length must be a multiple of 3 bytes")
    out = []
    for i in range(0, len(data), 3):
        x = int.from_bytes(data[i:i + 3], "little")
        out += [x & 0xFFF, x >> 12]
    return out


def main() -> None:
    rng = random.Random(18)
    k = 2048 // LIMB_BITS
    a, b = rng.getrandbits(2048), rng.getrandbits(2048)
    limbs, prods = limb_mul(to_limbs(a, k), to_limbs(b, k))
    print(f"2048-bit multiply: {k} limbs each, {prods} word products, matches Python: {from_limbs(limbs) == a * b}")
    print(f"256 coefficient products (one per pair in a schoolbook row): 1 word each, no carries across words")
    print(f"Barrett constant v = {V};  Montgomery R = 2^{R_BITS}, q' = {QPRIME}")
    lo, hi, bad = 10**9, -10**9, 0
    for a_ in range(-32768, 32768):
        t = barrett(a_)
        lo, hi = min(lo, t), max(hi, t)
        bad += (t - a_) % Q != 0
    print(f"Barrett over every int16 input: result range {lo}..{hi}, wrong residues: {bad}")
    wrong = 0
    for T in range(0, Q * R, 997):
        wrong += (montgomery_reduce(T) * R - T) % Q != 0
    print(f"Montgomery REDC: result * R == T (mod q) for every T tested, failures: {wrong}")
    print(f"REDC(5 * R mod q * 7 * R mod q) = {montgomery_reduce((5 * R % Q) * (7 * R % Q)) % Q}; 35 * R mod q = {35 * R % Q}")
    coeffs = [rng.randrange(Q) for _ in range(256)]
    blob = pack12(coeffs)
    print(f"packed 256 coefficients into {len(blob)} bytes; round trip ok: {unpack12(blob) == coeffs}")
    print(f"ML-KEM-768 public key = 3 * 384 + 32 = {3 * 384 + 32} bytes")
    for bad_in in ([4096, 0], [1, 2, 3]):
        try:
            pack12(bad_in)
        except ValueError as e:
            print("rejected:", bad_in, "->", e)


if __name__ == "__main__":
    main()
