# Modular reduction without division, and packing coefficients into bytes

**Why this chapter.** After every multiplication you must bring the result back below q. The obvious `x % q` uses a division instruction, which is slow and on some hardware takes a time that depends on the value. Two classic tricks avoid it. The second half shows how coefficients become the bytes you actually send.

## Idea: replace division by multiplication and a shift

Dividing by q is the same as multiplying by 1/q. Pick a large power of two, 2^26, and a whole number v ≈ 2^26 / q. Then multiplying by v and shifting right by 26 estimates the quotient without dividing.

**Barrett reduction** for q = 3329 uses v = round(2^26 / 3329) = 20159:

t = a − ((v · a + 2^25) >> 26) · q

t is congruent to a modulo q and lands in a small centered range. [Lab 18](/labs/lab18-limbs-reduction-packing.html) checks every 16-bit input and prints the range it returns (−1664 to 1664) and that no residue is wrong.

Small hand example: a = 10,000. v · a = 201,590,000. Add 2^25 = 33,554,432 to get 235,144,432. Shift right 26 (divide by 67,108,864 and drop the fraction) gives 3. Then t = 10,000 − 3 · 3329 = 13, and 10,000 mod 3329 is 13.

## Montgomery reduction

Montgomery keeps numbers in a scaled form, x·R mod q with R = 2^16, so that reduction needs only a multiplication, a mask and a shift. With q′ = −q⁻¹ mod R (3327 here, computed in the lab):

REDC(T) = (T + ((T · q′) mod R) · q) / R ≡ T · R⁻¹ (mod q)

The division by R is exact and is a shift. The price is converting in and out of the scaled form. ML-KEM's NTT code uses these ideas; the lab verifies REDC against the definition.

## Packing: from coefficients to bytes

An ML-KEM public key sends polynomial coefficients as bytes. Each coefficient is below 4096, so it needs 12 bits. Two coefficients make 24 bits, which is exactly 3 bytes. **ByteEncode₁₂** packs them little-endian:

256 coefficients × 12 bits ÷ 8 = **384 bytes** per polynomial.

ML-KEM-768 has k = 3, so the encoded vector t is 3 × 384 = 1152 bytes, plus the 32-byte seed ρ: **1184 bytes**, which is the public-key size in FIPS 203 (check it against the standard). The lab packs, unpacks and round-trips 256 random coefficients.

## Compression is a different step

Ciphertext compression (module 10) *rounds* coefficients to fewer bits (du and dv bits) and loses information on purpose. Packing is lossless. Do not confuse them.

## Decoding must reject bad input

A decoder receives untrusted bytes. The lab's `unpack12` rejects a length that is not a multiple of 3, and `pack12` rejects a value of 4096 or more. FIPS 203 also requires checking that decoded public-key coefficients are below q (the "modulus check"); see module 10 and the standard for the exact test.

## Educational, not standardized

These routines show the idea. Reference implementations choose constants and ranges carefully and are checked against known-answer tests (module 13, planned).
