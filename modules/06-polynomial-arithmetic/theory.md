# Theory: Polynomial Arithmetic

The chapters, in order, with their opening idea. Intuition comes first in each chapter, notation second.

## [Why rings? From a big matrix to one polynomial](/math/01-why-rings-from-a-matrix-to-a-polynomial.html)

Plain LWE hides a secret vector s behind a public matrix A:

## [Polynomial multiplication and the ring x^256 + 1](/kem/02-polynomial-multiplication.html)

ML-KEM works in **R_q = Z_q[x]/(x^256 + 1)** with **q = 3,329** (FIPS 203, section 2.4).

## [Polynomial arithmetic](/math/05-polynomial-arithmetic.html)

A polynomial is a sum of powers of x with coefficients. For example

## [Polynomial rings and modular polynomial reduction](/math/06-polynomial-rings.html)

Remember how arithmetic mod 12 keeps numbers on a clock. A **polynomial ring** does the same for polynomials: it keeps them small by adding one rule.
