# Roots of unity, evaluation and interpolation

**Why this chapter.** The NTT chapter states the transform and its speed. This chapter explains *why it works*, starting from a way of multiplying polynomials you may already know: sample them at points, multiply the samples, and recover the product from its samples.

## Polynomials are determined by their values

A polynomial of degree less than n is determined by its values at n distinct points. To multiply a(x) and b(x):

1. **Evaluate** both at enough points.
2. **Multiply the values** point by point: (a·b)(r) = a(r)·b(r).
3. **Interpolate** to get the coefficients of a·b back.

Step 2 costs n multiplications instead of n². The expense moves into steps 1 and 3, and the NTT makes those fast by choosing the points cleverly.

## Roots of unity

An element ψ modulo q is a **primitive 2n-th root of unity** if ψ²ⁿ = 1 and no smaller positive power is 1. For n a power of two this is equivalent to ψⁿ = −1. Example: modulo q = 17 with n = 8, ψ = 3. Its powers visit 3, 9, 10, 13, 5, 15, 11, 16, … and ψ⁸ = 16 = −1.

The polynomial x⁸ + 1 has the eight roots ψ¹, ψ³, ψ⁵, …, ψ¹⁵, which modulo 17 are {3, 5, 6, 7, 10, 11, 12, 14}. Each satisfies r⁸ = −1, which [lab 30](/labs/lab30-ntt-from-scratch.html) checks. Evaluating at these roots is the natural choice because multiplication in R_q = Z_q[x]/(xⁿ + 1) means "reduce modulo xⁿ + 1", and at a root of xⁿ + 1 the reduction vanishes: it makes no difference.

## The transform and its speed

The **negacyclic NTT** of a is the list of values a(ψ^(2i+1)). Direct evaluation costs n² multiplications. The Cooley-Tukey idea (1965, for the complex Fourier transform) splits a into even and odd coefficients, evaluates each half at the squares of the points, and combines: about (n/2)·log₂ n multiplications per transform.

For n = 256 the lab counts 4,352 multiplications for a whole polynomial product (two forward transforms, a pointwise product and an inverse transform) against 65,536 for schoolbook: about 15 times fewer. The exact ratio in time depends on the implementation.

## Which primes allow a full transform

A complete transform needs a 2n-th root of unity, so 2n must divide q − 1:

| Scheme | q | q − 1 | 512th root? |
| --- | --- | --- | --- |
| ML-KEM | 3329 | 2⁸ · 13 | no (only 256th) |
| Falcon (FN-DSA) | 12289 | 2¹² · 3 | yes |
| ML-DSA | 8,380,417 | 2¹³ · 1023 | yes |

ML-KEM's modulus has a 256th root of unity (ζ = 17) but not a 512th. So x²⁵⁶ + 1 cannot be split into 256 linear factors; it splits into **128 quadratic factors** x² − ζ^k. ML-KEM's NTT stops one layer early, and its "pointwise" multiplication is a small multiplication of degree-1 polynomials in each of the 128 slots (module 10, lab 11).

## Educational, not standardized

The lab's transform is a clear recursive version. Implementations use in-place loops, precomputed tables and constant-time modular arithmetic (module 4).
