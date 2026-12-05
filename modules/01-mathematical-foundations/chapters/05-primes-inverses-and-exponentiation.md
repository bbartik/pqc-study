# Primes, inverses and fast exponentiation

**Why this chapter.** Chapter 1 used "inverse" and "mod q" freely. Here is where inverses come from, why the modulus in ML-KEM is a prime, and how to raise a number to a huge power without a huge amount of work. All three are used again in the NTT (module 9) and in Diffie-Hellman and RSA (module 2).

## Primes make division possible

A prime is a whole number greater than 1 whose only divisors are 1 and itself. Modulo a prime q, every nonzero number has a multiplicative inverse, so you can divide. Modulo a composite number such as 9, 6 has no inverse (6 and 9 share the factor 3), and [lab 26](/labs/lab26-primes-inverses-exponentiation.html) shows the error.

A **sieve** finds primes by crossing out multiples: start with 2, cross out 4, 6, 8, …; take the next survivor, 3, and cross out 6, 9, …. What survives below 60 is 2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59. ML-KEM uses q = 3329, which is prime; ML-DSA uses q = 8,380,417.

## The extended Euclidean algorithm

The Euclidean algorithm finds gcd(a, b) by repeated division. To find the inverse of 17 modulo 3329, divide until the remainder is 0:

| Step | Division |
| --- | --- |
| 1 | 3329 = 195 · 17 + 14 |
| 2 | 17 = 1 · 14 + 3 |
| 3 | 14 = 4 · 3 + 2 |
| 4 | 3 = 1 · 2 + 1 |
| 5 | 2 = 2 · 1 + 0 |

The last nonzero remainder is the gcd, 1, so 17 has an inverse. Running the steps backwards expresses 1 as a combination: 17 · 1175 + 3329 · (−6) = 1. Reduce mod 3329 and the second term vanishes, so 17 · 1175 ≡ 1, and **17⁻¹ = 1175**. Check: 17 · 1175 = 19,975 = 6 · 3329 + 1.

## Fast exponentiation

Computing 3¹⁰⁰⁰ mod 3329 by multiplying 999 times works but is wasteful. **Square and multiply** writes the exponent in binary (1000 = 1111101000₂) and squares repeatedly: the lab does it in 16 multiplications and checks the answer, 391, against Python's built-in `pow`. The cost grows with the *number of bits* of the exponent, which is why 2048-bit RSA exponents are practical.

## Fermat's little theorem

For a prime q and a not divisible by q, a^(q−1) ≡ 1 (mod q). So a^(q−2) is the inverse of a: 7³³²⁷ mod 3329 = 2378 = 7⁻¹. This is a second way to invert, slower than Euclid but simple to write.

It is not a primality *proof*: 4¹⁴ ≡ 1 (mod 15) although 15 is not prime. Real primality tests are stronger variants of the idea.

## Why 3329

q − 1 = 3328 = 2⁸ · 13. The factor 2⁸ means a primitive 256th root of unity exists modulo 3329, the number the ML-KEM NTT is built on (module 9, [lab 30](/labs/lab30-ntt-from-scratch.html)).

## Educational, not standardized

The inversion and exponentiation here are not constant-time. Secret-dependent exponents and inverses need constant-time implementations (module 13).
