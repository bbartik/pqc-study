# Modular arithmetic

You already use modular arithmetic every day. A clock has 12 positions, so 10 o'clock plus 5 hours is 3 o'clock, not 15. In math notation, 15 mod 12 = 3. Post-quantum cryptography does all of its arithmetic this way, with a different clock size called the **modulus**, written q.

*Related lab: [Lab 1, modular arithmetic](/labs/lab01-modular-arithmetic.html).*

## The rule

**a mod q** is the remainder when you divide a by q, always written as a number from 0 up to q − 1.

With q = 32:

| a | Work | a mod 32 |
| --- | --- | --- |
| 7 | 7 is already below 32 | 7 |
| 32 | 32 − 32 | 0 |
| 39 | 39 − 32 | 7 |
| 100 | 100 − 3×32 = 100 − 96 | 4 |

## Negative numbers

A negative number is reduced by adding q until it lands in 0 to q − 1.

- −3 mod 32: −3 + 32 = **29**.
- −45 mod 32: −45 + 64 = **19**. (One 32 is not enough: −45 + 32 = −13.)

Think of the clock: three steps backwards from 0 puts you on 29.

> **Programming trap.** Python's `%` gives −3 % 32 = 29, which matches the math. C, C++ and Java give −3 for the same expression. If you port code from Python to C, wrap the result: `((a % q) + q) % q`.

## Wraparound: the circle picture

Draw q equally spaced points on a circle, numbered 0 to q − 1 clockwise. Adding q takes you around once and back to where you started. Every integer lands on exactly one point. Two numbers that land on the same point are called **congruent**, written a ≡ b (mod q).

This is why 3 and 29 are *close* when q = 32: they are only 6 steps apart going around the 0 point. Their ordinary difference, 26, is misleading. Decryption in LWE depends on this: a small error of −3 and a small error of +3 both stay near 0 on the circle, even though −3 shows up as 29.

**Circle distance** between x and y is the shorter way around: min((x − y) mod q, q − (x − y) mod q).

## Two ways to write the same number

| Form | Range | Use |
| --- | --- | --- |
| Standard | 0 to q − 1 | Storing and transmitting values |
| Centered | −q/2 < x ≤ q/2 | Judging how *big* a value really is |

With q = 32: 29 in standard form is −3 in centered form. 19 is −13. Noise is always measured in centered form, because "small" means close to 0 on the circle.

## Arithmetic still works

You can reduce at any stage and the result is the same:

(a + b) mod q = ((a mod q) + (b mod q)) mod q, and the same for multiplication.

Example, q = 32: (27 + 27) mod 32 = 54 mod 32 = 22. Or reduce first: 27 + 27 = 54, 54 − 32 = 22.

## Division and inverses

There is no division, but some numbers have an **inverse**: a number a⁻¹ with a × a⁻¹ ≡ 1 (mod q).

- 5 × 13 = 65 = 2×32 + 1, so 13 is the inverse of 5 mod 32.
- 16 has no inverse mod 32, because every multiple of 16 is 0 or 16 mod 32, never 1.

An inverse exists exactly when a and q share no common factor (gcd(a, q) = 1). For q = 32 that rules out every even number. For a **prime** q such as ML-KEM's 3,329, every nonzero number has an inverse. That is one reason real schemes pick prime moduli.

## What matters for PQC

- All keys, ciphertexts and signatures are lists of numbers mod q.
- "Noise" is a number near 0 on the circle.
- Decryption works by checking which of two circle positions a value is nearest to.
