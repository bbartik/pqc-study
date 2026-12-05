# Lattice reduction and attacks on LWE

**Why this chapter.** Security of ML-KEM and ML-DSA is not proven; it rests on the belief that no algorithm solves the underlying lattice problems at the chosen sizes. The main known attacks are lattice reduction algorithms. Writing the simplest one and watching it succeed on tiny instances and fail on slightly larger ones shows what "parameter choice" actually means.

## Intuition: straightening a crooked ruler set

A lattice has many bases (module 5). A good basis has short, nearly perpendicular vectors, and closest-vector questions become easy. A bad basis of the same lattice hides the structure. **Lattice reduction** turns a bad basis into a better one.

In two dimensions the answer is old and exact (Lagrange and Gauss). [Lab 23](/labs/lab23-lll-and-lwe-attack.html) takes the basis (1, 0), (1000, 1), which looks terrible, and reduces it to (1, 0), (0, 1). It also takes a second basis of the same lattice with entries in the hundreds and reduces that.

## LLL

The Lenstra-Lenstra-Lovász algorithm (1982) does this in any dimension, in polynomial time. It keeps two properties:

- **Size reduced:** each basis vector has small components along the earlier Gram-Schmidt directions (|μ| ≤ 1/2).
- **Lovász condition:** consecutive Gram-Schmidt vectors do not shrink too fast; if they do, swap them.

It repeats until both hold. The lab implements it with exact fractions and checks the result with an `is_lll_reduced` function.

LLL's guarantee is weak: the shortest vector it finds can be longer than the true shortest by a factor exponential in the dimension. In practice it does much better on small instances. For large dimension, stronger algorithms (BKZ and others) trade running time for quality. Their cost grows quickly, which is the quantity parameter selection tries to make out of reach.

## Turning LWE into a closest-vector problem

Given b = As + e (mod q) with small e, the set of vectors Ay mod q is a lattice, and b is close to it. The attack in the lab:

1. build a basis of that q-ary lattice (needs the top block of A invertible mod q);
2. append the row (b, 1);
3. run LLL; look for a reduced row ending in ±1 whose other entries are small. That row is (±e, ±1);
4. recover s from b − e by solving a linear system mod q.

With n = 4, m = 14 samples and q = 97 the lattice has dimension 15. The lab recovers the secret for noise up to ±8 and fails at ±16 and ±32. This is the lesson: **the noise is what makes LWE hard**. With no noise it is Gaussian elimination (module 1), and too much noise makes decryption fail (module 3). Parameters sit between the two.

The effect of the secret length is similar: with the same samples, a longer secret leaves the target relatively further from the lattice, and the attack succeeds for smaller noise. The lab's exercise shows the trend for n = 4, 6 and 8.

## What this does not show

This is a 15-dimensional toy. It says nothing about ML-KEM-512, whose lattice problem has dimension in the hundreds to thousands with carefully chosen noise. The standards' security categories (FIPS 203 and 204) are defined relative to the cost of breaking AES and SHA-3, and the estimates come from published cryptanalysis, not from this lab.

## Educational, not standardized

Slow, exact-arithmetic LLL for teaching. Real attacks and estimators use optimized libraries and much more refined strategies.
