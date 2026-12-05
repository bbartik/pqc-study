# Theory: Mathematical Foundations

The chapters, in order, with their opening idea. Intuition comes first in each chapter, notation second.

## [Modular arithmetic](/math/01-modular-arithmetic.html)

You already use modular arithmetic every day. A clock has 12 positions, so 10 o'clock plus 5 hours is 3 o'clock, not 15. In math notation, 15 mod 12 = 3. Post-quantum cryptography does all of its arithmetic this way, with a different clock size called the **modulus**, written q.

## [Vectors, matrices and dot products](/math/02-vectors-and-matrices.html)

A **vector** is an ordered list of numbers. Its **dimension** is how many numbers it holds.

## [Matrix transpose and why orientation is only a convention](/math/03-transpose-and-orientation.html)

The **transpose** of a matrix flips it across its diagonal: rows become columns. It is written with a superscript T.

## [Linear systems and Gaussian elimination](/math/04-linear-systems.html)

Suppose we know the first two entries of sA for an unknown s = [s₁, s₂], using columns 2 and 3 of A:

## [Primes, inverses and fast exponentiation](/modules/01-mathematical-foundations/ch-05-primes-inverses-and-exponentiation.html)

A prime is a whole number greater than 1 whose only divisors are 1 and itself. Modulo a prime q, every nonzero number has a multiplicative inverse, so you can divide. Modulo a composite number such as 9, 6 has no inverse (6 and 9 share the factor 3), and [lab 26](/labs/lab26-primes-inverses-exponentiation.html) shows t
