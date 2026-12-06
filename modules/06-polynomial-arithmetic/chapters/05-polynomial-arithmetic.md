# Polynomial arithmetic

*Related lab: [Lab 9, polynomial arithmetic](/labs/lab09-polynomial-arithmetic.html).*

*Wondering why we are using polynomials at all? [Why rings?](/math/01-why-rings-from-a-matrix-to-a-polynomial.html) explains the motivation.*

## Polynomials as lists of coefficients

A polynomial is a sum of powers of x with coefficients. For example

p(x) = 3 + 2x + 5x²

can be stored as the coefficient list [3, 2, 5], lowest power first. The **degree** is the highest power that has a nonzero coefficient, so p has degree 2.

ML-KEM and ML-DSA use polynomials with 256 coefficients. In code they are just arrays of 256 numbers.

## Adding

Add matching coefficients.

(3 + 2x + 5x²) + (1 + 4x) = 4 + 6x + 5x².

## Multiplying

Multiply every term of one polynomial by every term of the other, and collect equal powers of x. The rule is x^i · x^j = x^(i+j).

(1 + 2x)(3 + x) = 1·3 + 1·x + 2x·3 + 2x·x = 3 + x + 6x + 2x² = 3 + 7x + 2x².

In coefficient lists: [1, 2] × [3, 1] = [3, 7, 2]. This is the same as the "convolution" signal-processing people know: slide one list across the other and add products.

Multiplying two polynomials of degree 255 gives degree 510, which is too big for a 256-entry list. The next chapter shows the trick that fixes that.

## Coefficients mod q

In PQC the coefficients are reduced mod q after every operation. With q = 17:

(5 + 9x)(4 + 8x) = 20 + 40x + 36x + 72x² = 20 + 76x + 72x², reduced mod 17 → 3 + 8x + 4x².
