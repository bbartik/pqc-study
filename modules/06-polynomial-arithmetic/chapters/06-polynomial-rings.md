# Polynomial rings and modular polynomial reduction

*Related lab: [Lab 9, polynomial arithmetic](/labs/lab09-polynomial-arithmetic.html).*

## The ring Z_q[x]/(x^n + 1)

Remember how arithmetic mod 12 keeps numbers on a clock. A **polynomial ring** does the same for polynomials: it keeps them small by adding one rule.

ML-KEM and ML-DSA use the ring

**R_q = Z_q[x] / (x^256 + 1)**

Read it as: polynomials with coefficients mod q, where x^256 is replaced by −1. Every element has degree at most 255, so it fits in 256 coefficients.

## The wrap rule

Because x^256 = −1:

- x^256 → −1
- x^257 → −x
- x^258 → −x²
- and in general x^(256+k) → −x^k.

Anything that goes past the top wraps around to the bottom **with its sign flipped**. This is called **negacyclic** wraparound. (Plain cyclic wraparound would not flip the sign.)

## A small example you can do by hand

Use n = 4 to keep it readable: the ring Z₁₇[x]/(x⁴ + 1). Here x⁴ = −1.

Multiply a = 1 + 2x + 3x³ and b = 4 + x²:

1. Expand: (1 + 2x + 3x³)(4 + x²) = 4 + x² + 8x + 2x³ + 12x³ + 3x⁵ = 4 + 8x + x² + 14x³ + 3x⁵.
2. Wrap x⁵ = x⁴·x = −x, so 3x⁵ = −3x.
3. Collect: 4 + (8 − 3)x + x² + 14x³ = 4 + 5x + x² + 14x³.
4. Reduce coefficients mod 17: all already in 0 to 16.

Result: **[4, 5, 1, 14]**. Lab 9 checks this.

## Why x^n + 1?

- It keeps products the same size as the inputs (n coefficients).
- n a power of two makes the **Number Theoretic Transform** fast: x^n + 1 factors cleanly modulo q when q has the right form.
- It gives the ring useful structure. This structure is also why ring and module variants of LWE are considered slightly different assumptions from plain LWE.

## Looking ahead

A polynomial multiplication in this ring is exactly what makes ML-KEM fast. Instead of a huge matrix, the public "matrix" entries are polynomials. The [LWE to ML-KEM chapters](/kem/) show how.
