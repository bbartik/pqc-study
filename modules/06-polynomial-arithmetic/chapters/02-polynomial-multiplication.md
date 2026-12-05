# Polynomial multiplication and the ring x^256 + 1

*Related labs: [Lab 9](/labs/lab09-polynomial-arithmetic.html) and [Lab 10](/labs/lab10-module-lwe.html).*

## The ring in FIPS 203

ML-KEM works in **R_q = Z_q[x]/(x^256 + 1)** with **q = 3,329** (FIPS 203, section 2.4).

- Every element is a polynomial of **degree at most 255**, stored as 256 coefficients in the range 0 to 3,328.
- x^256 = −1, so a product that spills past x^255 wraps around with a sign flip ([polynomial rings](/math/06-polynomial-rings.html)).
- This lab-sized example generalizes directly: [lab 9](/labs/lab09-polynomial-arithmetic.html) does n = 4, the standard does n = 256.

## Why the cost matters

Schoolbook multiplication of two 256-coefficient polynomials needs 256 × 256 = **65,536** coefficient multiplications. ML-KEM-768 encapsulation performs 12 polynomial multiplications (nine for the 3 × 3 matrix times a vector of polynomials, three for the dot product with the public vector). Without something faster, ML-KEM would be slow.

## Why q = 3,329

q is prime, and q − 1 = 3,328 = 2⁸ × 13, so 256 divides q − 1 (3,329 = 13 × 256 + 1). That means the field Z_q contains a primitive 256th root of unity. FIPS 203 uses **ζ = 17**: 17^128 ≡ −1 and 17^256 ≡ 1 (mod 3,329). A root of this kind is what the Number Theoretic Transform needs ([next page](/kem/03-ntt.html)).

Z_q has no 512th root of unity, because 512 does not divide q − 1 = 3,328. That is why the transform in ML-KEM stops one step early and leaves pairs of coefficients, described next.

## Why x^256 + 1 (and not x^256 − 1)

- x^256 + 1 is irreducible over the integers (it is a cyclotomic polynomial). That links the ring to the well-studied "ideal lattice" problems. By contrast x^256 − 1 has the factor x − 1, which would give an attacker an easy small projection of the problem.
- Modulo q = 3,329 it factors, and that factoring is exactly what the NTT uses.
- n a power of two makes the transform's recursive splitting clean.
- Products stay 256 coefficients long, so keys and ciphertexts keep a fixed size.

Next: [the Number Theoretic Transform](/kem/03-ntt.html).
