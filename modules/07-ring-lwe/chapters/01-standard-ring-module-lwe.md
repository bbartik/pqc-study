# Standard LWE, Ring-LWE and Module-LWE

> **Educational simplification.** The toy scheme in the [LWE tutorial](/lwe/) is Regev-style and insecure. This page and the next five show how the real standard, FIPS 203 (ML-KEM), changes it. Where a statement describes the standardized algorithm, it says so.

## The problem stays the same

All three variants hide a secret behind noisy linear equations:

**b = sA + e (mod q)** (row convention, as in the tutorial) or **t = As + e** (column convention, as in FIPS 203).

What changes is *what the entries are* and *how big A is*.

## Standard LWE: entries are integers

In the tutorial, A was a 2 × 3 grid of integers. A real plain-LWE scheme needs hundreds of rows and columns to be hard, so A has tens of thousands of integers. Public keys are large. FrodoKEM, a plain-LWE KEM that is not a NIST standard, has public keys of about 9.6 KB for its smallest parameter set, compared with 800 bytes for the smallest ML-KEM.

## Ring-LWE: entries are polynomials

Replace each integer by a polynomial in the ring R_q = Z_q[x]/(x^n + 1) ([polynomial rings](/math/06-polynomial-rings.html)). One polynomial of n coefficients now describes a whole n × n block, because multiplying by a polynomial is multiplying by a structured matrix.

### Worked example: a polynomial is a matrix

Take n = 4, q = 17 and a = 1 + 2x + 3x³, stored as [1, 2, 0, 3]. Multiplying a by b = [b0, b1, b2, b3] in the ring is the matrix–vector product

```
| a0 -a3 -a2 -a1 |   | b0 |        |  1 -3  0 -2 |
| a1  a0 -a3 -a2 | · | b1 |   =    |  2  1 -3  0 |  · b
| a2  a1  a0 -a3 |   | b2 |        |  0  2  1 -3 |
| a3  a2  a1  a0 |   | b3 |        |  3  0  2  1 |
```

Every row is the row above, shifted right, with the entry that wraps around negated. That sign flip is the rule x⁴ = −1.

Try b = [4, 0, 1, 0] (that is 4 + x²):

- row 1: 1·4 + (−3)·0 + 0·1 + (−2)·0 = **4**
- row 2: 2·4 + 1·0 + (−3)·1 + 0·0 = 8 − 3 = **5**
- row 3: 0·4 + 2·0 + 1·1 + (−3)·0 = **1**
- row 4: 3·4 + 0·0 + 2·1 + 1·0 = **14**

The result [4, 5, 1, 14] is the same product computed in the [polynomial rings chapter](/math/06-polynomial-rings.html) and in [lab 9](/labs/lab09-polynomial-arithmetic.html).

So a ring element stores n numbers but acts like an n × n matrix. A public key shrinks by roughly a factor of n.

The trade-off is structure. The matrix is no longer arbitrary, so the problem is a different assumption from plain LWE. Today no attack is known that exploits the structure for the parameters used in ML-KEM, but the structure is the reason cryptographers prefer to keep the amount of it small.

## Module-LWE: a matrix of polynomials

Module-LWE sits in between. A is a **k × k matrix whose entries are polynomials**. The secret s is a vector of k polynomials, and so are e, r and the other noise vectors.

| Variant | Entries of A | Public key size | Flexibility |
| --- | --- | --- | --- |
| Standard LWE | integers | large | change matrix size |
| Ring-LWE | 1 polynomial (k = 1) | small | change the ring size n, which also changes the NTT code |
| Module-LWE | k × k polynomials | medium | change k, keep the same ring and the same fast code |

ML-KEM and ML-DSA use Module-LWE. ML-KEM fixes the ring at n = 256 and q = 3,329, and varies k between 2 (ML-KEM-512), 3 (ML-KEM-768) and 4 (ML-KEM-1024). The underlying lattice dimension is 256·k: 512, 768 or 1,024. All three sets reuse the same polynomial arithmetic, which keeps implementations small and fast.

## What you carry forward

- Everything in the tutorial (key generation, the same r in u and v, cancellation, rounding, the q/4 threshold) works the same way. Only the objects changed: integers became polynomials.
- An encapsulation key holds k polynomials (384 bytes each, at 12 bits per coefficient) plus a 32-byte seed from which A is regenerated. That gives the 384k + 32 byte formula: 800, 1,184 and 1,568 bytes.

Next: [polynomial multiplication and the ring x^256 + 1](/kem/02-polynomial-multiplication.html).
