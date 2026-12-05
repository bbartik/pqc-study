# Big integers and limbs: RSA versus lattices

**Why this chapter.** Classical and post-quantum cryptography do arithmetic on very different shapes of number. Seeing the difference explains why ML-KEM is fast on small devices and why its performance problems are different from RSA's.

## RSA: one huge number

An RSA modulus is about 2048 bits. No machine word holds that, so software stores it as **limbs**: digits in base 2^32 (or 2^64), the way you write 1,234 as digits in base 10. Multiplication is the schoolbook method you learned, with limbs as digits and carries between them:

- two k-limb numbers need k² word products;
- every product can carry into the next limb;
- the cost grows with the square of the key length.

[Lab 18](/labs/lab18-limbs-reduction-packing.html) multiplies two 2048-bit numbers as 64 limbs each (4,096 word products) and checks the answer against Python's own integers.

## ML-KEM: many tiny numbers

An ML-KEM polynomial is 256 separate coefficients, each below 3329, each fitting a 16-bit word. Nothing carries between coefficients. Addition is an independent add per slot, which suits SIMD vector instructions: add 16 coefficients in one instruction.

The cost moved. After each multiplication you must reduce modulo q (next chapter), and polynomial multiplication needs n² coefficient products unless you use the NTT (module 9).

| | RSA-2048 | ML-KEM-768 |
| --- | --- | --- |
| Basic object | one 2048-bit number | 3 × 256 coefficients, each ≤ 12 bits |
| Carries between words | yes | no |
| Dominant operation | big-number multiply and modular exponentiation | polynomial multiply, reduction, hashing |
| Natural parallelism | limited | across coefficients |

This is a conceptual contrast, not a benchmark: speed depends on the implementation and the hardware, and this repository does not claim a ratio.

## Educational, not standardized

The limb routine in the lab is the textbook method. It is not constant-time and not what a cryptographic library ships.
