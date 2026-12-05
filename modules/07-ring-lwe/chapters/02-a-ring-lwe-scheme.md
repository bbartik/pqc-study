# A Ring-LWE scheme in one polynomial

**Why this chapter.** The earlier chapter compared standard, Ring and Module LWE in a table. Here is Ring-LWE as a working scheme you can run, so you can see exactly what "replace a matrix by one polynomial" means and what it saves.

## The idea

In plain LWE the public key contains an n × n matrix A, which is n² numbers. In Ring-LWE the matrix is replaced by a single polynomial a in R_q = Z_q[x]/(xⁿ + 1), which is n numbers. The equation keeps its shape:

b = a·s + e

where s and e are polynomials with small coefficients.

## The matrix hiding inside a polynomial

Multiplying by a fixed polynomial a is a linear operation on the coefficients of the other factor, so it equals a matrix. Column j of that matrix is a·xʲ, and because xⁿ = −1 the coefficients that wrap past degree n − 1 return with a **minus sign**. The result is a **negacyclic matrix**: each row is the previous one shifted, with the wrapped entry negated.

With n = 4 and a = 1 + 2x + 3x² + 4x³ the matrix is

|  1 | −4 | −3 | −2 |
| --- | --- | --- | --- |
|  2 |  1 | −4 | −3 |
|  3 |  2 |  1 | −4 |
|  4 |  3 |  2 |  1 |

(take every entry mod q). [Lab 29](/labs/lab29-ring-lwe-toy.html) builds this matrix for n = 8 and verifies that a·s equals M·s.

So Ring-LWE is LWE with a **structured** matrix: n numbers describe n² entries.

## The scheme

Key generation: pick a uniform, s and e small; public key (a, b = a·s + e), secret key s.

Encrypt a message m (one bit per coefficient, stored at 0 or ⌊q/2⌋): pick small r, e₁, e₂ and send

u = a·r + e₁, v = b·r + e₂ + m.

Decrypt: v − s·u = (e·r + e₂ − s·e₁) + m. The bracket is small, so rounding recovers m. This is the same algebra as chapter 4 of module 3, with polynomials in place of integers.

## What it saves, and what it costs

| | Plain LWE (n = 256) | Ring-LWE (n = 256) |
| --- | --- | --- |
| Public matrix | 256 × 256 = 65,536 numbers | 256 numbers |
| Multiplication | matrix times vector, n² | polynomial product, O(n log n) with the NTT |

The cost is an assumption. The hardness of Ring-LWE is tied to *ideal lattices* (Lyubashevsky, Peikert and Regev, 2010), which have extra algebraic structure that plain lattices lack. No attack is known that uses that structure to beat the generic attacks at standardised parameters, but it is a stronger assumption in principle. **Module-LWE** (module 8), used by ML-KEM and ML-DSA, takes small matrices of polynomials as a compromise.

## Noise behaves as before

The residual noise is a sum of products of small polynomials, so it grows quadratically with the noise width. The lab shows decryption working with small noise and failing as the uniform noise bound goes from 8 to 16 to 32, matching a hand estimate.

## Educational, not standardized

n = 8, no NTT, no compression, no Fujisaki-Okamoto transform. Not ML-KEM, and not secure.
