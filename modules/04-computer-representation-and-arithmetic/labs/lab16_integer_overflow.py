"""Lab 16: Fixed-width integers and overflow, with the numbers ML-KEM uses.

EDUCATIONAL ONLY. Standard library only. Not constant-time, not for production.
Run: python3 lab16_integer_overflow.py

Learning objectives
  * Simulate a w-bit signed or unsigned machine integer, with wraparound.
  * See that wraparound is arithmetic modulo 2^w, a different modulus from q.
  * Find the exact operations where ML-KEM coefficients (q = 3329) overflow 16 and 32 bits.
  * Choose a safe accumulator width from a bound, instead of by trial and error.

Mathematical background
  A w-bit unsigned integer holds 0 .. 2^w - 1 and every result is reduced mod 2^w.
  A w-bit signed integer (two's complement) holds -2^(w-1) .. 2^(w-1) - 1 and is the same
  bit pattern read differently: wrap(x) = ((x + 2^(w-1)) mod 2^w) - 2^(w-1).
  Python integers never overflow, so this lab wraps by hand to show what C, Rust or NumPy do.
  A coefficient of ML-KEM is below q = 3329 < 2^12. One product is below 3329^2 = 11,082,241,
  which needs 24 bits. A dot product of 256 such terms is below 256 * 3328^2 (about 2.8 billion),
  which is more than 2^31 - 1, so a 32-bit signed accumulator can overflow.
  The safe width is the bit length of the largest possible value, plus one bit for the sign.

Expected output
  q = 3329   coefficient bit length = 12
  wrap_signed(200, 8) = -56   wrap_unsigned(200, 8) = 200
  wrap_signed(32768, 16) = -32768   wrap_unsigned(32768, 16) = 32768
  wrap_signed(70000, 16) = 4464   wrap_unsigned(70000, 16) = 4464
  wrap_signed(-1, 16) = -1   wrap_unsigned(-1, 16) = 65535
  largest product of two coefficients = 11075584  fits int16: False  fits int32: True
  as int16 that product reads 0, which is wrong by a multiple of 2^16
  largest 256-term dot product = 2835349504  fits int32: False  safe width = 33 bits
  with centered coefficients the bound is 708837376  fits int32: True  safe width = 31 bits
  wrapping 3329 * 3329 mod 2^16 and then mod q gives 3328; the true answer is 0
  1700 * 1900 = 3230000; int16 sees 18736; correct mod q = 870, int16 then mod q = 2091

Exercises
  1. Change W to 8. What is wrap_signed(200, 8)? Explain the sign change using the bit pattern.
  2. A sum of 256 coefficients, each at most 3328, needs how many bits? Check with safe_width.
  3. Find the smallest x >= 0 where x * x overflows signed 16 bits. Confirm with the function.
"""
Q = 3329
N = 256


def wrap_unsigned(x: int, w: int) -> int:
    return x % (1 << w)


def wrap_signed(x: int, w: int) -> int:
    half = 1 << (w - 1)
    return ((x + half) % (1 << w)) - half


def fits_signed(x: int, w: int) -> bool:
    return -(1 << (w - 1)) <= x < (1 << (w - 1))


def safe_width(max_abs: int) -> int:
    """Smallest signed width that holds every value in -max_abs .. max_abs."""
    if max_abs < 0:
        raise ValueError("max_abs must be non-negative")
    w = 1
    while not fits_signed(max_abs, w) or not fits_signed(-max_abs, w):
        w += 1
    return w


def main() -> None:
    print("q =", Q, "  coefficient bit length =", (Q - 1).bit_length())
    for x, w in ((200, 8), (32768, 16), (70000, 16), (-1, 16)):
        print(f"wrap_signed({x}, {w}) = {wrap_signed(x, w)}   wrap_unsigned({x}, {w}) = {wrap_unsigned(x, w)}")
    prod = (Q - 1) * (Q - 1)
    print(f"largest product of two coefficients = {prod}  fits int16: {fits_signed(prod, 16)}  fits int32: {fits_signed(prod, 32)}")
    print(f"as int16 that product reads {wrap_signed(prod, 16)}, which is wrong by a multiple of 2^16")
    dot = N * prod
    print(f"largest 256-term dot product = {dot}  fits int32: {fits_signed(dot, 32)}  safe width = {safe_width(dot)} bits")
    # centered coefficients are smaller, which is why reference code reduces to (-q/2, q/2]
    cprod = N * (Q // 2) ** 2
    print(f"with centered coefficients the bound is {cprod}  fits int32: {fits_signed(cprod, 32)}  safe width = {safe_width(cprod)} bits")
    print(f"wrapping 3329 * 3329 mod 2^16 and then mod q gives {wrap_unsigned(3329 * 3329, 16) % Q}; the true answer is {3329 * 3329 % Q}")
    a, b = 1700, 1900
    print(f"1700 * 1900 = {a * b}; int16 sees {wrap_signed(a * b, 16)}; correct mod q = {a * b % Q}, int16 then mod q = {wrap_signed(a * b, 16) % Q}")


if __name__ == "__main__":
    main()
