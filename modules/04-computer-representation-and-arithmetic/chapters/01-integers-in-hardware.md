# Integers in hardware: words, overflow and two moduli

**Why this chapter.** Every number in ML-KEM lives in a machine word. If you do not know exactly when a word overflows, you can write code that is mathematically correct and still returns wrong answers, or leaks the secret through timing. Nothing here is new mathematics; it is the bookkeeping that makes the earlier modules run on a computer.

## The intuition: a counter that rolls over

A car odometer with three digits shows 999 and then 000. It computes modulo 1000 without being told to. A computer word does the same, with 2^w instead of 1000. A 16-bit word holds 0 to 65,535 and rolls over after 65,535.

Cryptography already works modulo something: a prime q (3329 for ML-KEM). The hardware works modulo 2^w. These are two different clocks. Code is correct only when the hardware clock never rolls over before you have reduced by the cryptographic one, or when the rollover is exactly what you intended.

## Unsigned and signed

An unsigned w-bit integer stores 0 to 2^w − 1 and every result is reduced mod 2^w.

A signed w-bit integer uses **two's complement**: the same bit patterns, read so that the top half means negative. It holds −2^(w−1) to 2^(w−1) − 1. In formula, a value x is stored as

wrap(x) = ((x + 2^(w−1)) mod 2^w) − 2^(w−1).

Small example with w = 8: 200 does not fit (the maximum is 127). The pattern for 200 is `11001000`; read as signed it is −56, and 200 − 256 = −56. This is the whole story of signed overflow: you land 2^w away from where you meant to be.

## What overflow does to a coefficient

One ML-KEM coefficient is below q = 3329, which fits in 12 bits. That looks small, but arithmetic grows:

| Operation | Largest value | Bits needed (signed) |
| --- | --- | --- |
| one coefficient | 3328 | 13 |
| product of two | 3328² = 11,075,584 | 25 |
| sum of 256 products | 256 · 3328² ≈ 2.84 × 10⁹ | 33 |

So a plain 16-bit word cannot hold a product, and a 32-bit signed word can overflow on a worst-case 256-term sum. [Lab 16](/labs/lab16-integer-overflow.html) computes these bounds and shows a wrong answer produced by wrapping.

**Reference code reduces eagerly and uses centered coefficients** (values in about −q/2 to q/2) so the bounds shrink. With centered inputs the same sum is below 256 · 1664² ≈ 7.1 × 10⁸, which fits in 31 bits.

## Choosing a width from a bound

Do not pick a type by trying inputs. Compute the largest possible magnitude, then take its bit length plus one for the sign. A test on random data can pass for years and fail on the one input where every coefficient is 3328. [Lab 17](/labs/lab17-numpy-polynomial-arithmetic.html) shows exactly this.

## Educational, not standardized

Everything in this chapter's labs is educational code. Real implementations (FIPS 203 reference code, vetted libraries) use specific, reviewed reduction and width choices, and are tested against known answers (module 13, planned).
