# Good and bad bases

**Why this chapter.** The previous chapter introduced lattices. Their cryptographic value comes from one fact: the same lattice can be described by a basis that makes hard problems easy, or by one that hides them. Seeing this in two dimensions, where you can check everything by hand, makes the high-dimensional claim believable.

## One lattice, many bases

The vectors (7, 1) and (−1, 6) generate a lattice: all integer combinations a(7, 1) + b(−1, 6). Replace them by two other combinations, say 5 times the first plus 3 times the second and 7 times the first plus 4 times the second. Because the matrix [[5, 3], [7, 4]] has determinant 5 · 4 − 3 · 7 = −1, it is **unimodular** and the new basis (32, 23), (45, 31) generates exactly the same lattice. [Lab 28](/labs/lab28-good-and-bad-bases.html) builds it.

The first basis is short and its vectors are nearly perpendicular: **good**. The second is long and nearly parallel: **bad**. A measure is the Hadamard ratio, 1 for an orthogonal basis and near 0 for a skewed one. The lab prints 1.000 for the good basis and 0.141 for the bad one.

## Why the good basis solves closest-vector problems

The closest-vector problem (CVP): given a point t not on the lattice, find the nearest lattice point. **Babai rounding** writes t as real multiples of the basis vectors, rounds each multiple to a whole number, and returns that lattice point. It is correct when the gap between t and its nearest lattice point is small compared with the basis vectors' *shape*.

With 2,000 targets, each within 2.5 of a lattice point in both coordinates:

| Basis used | Right answer found |
| --- | --- |
| good (7, 1), (−1, 6) | 100.0% |
| bad (32, 23), (45, 31) | 19.7% |

The same lattice, the same targets; only the description changed. Applying **Gauss reduction** to the bad basis gives (−1, 6), (−7, −1) in three steps: a good basis again, and Babai on it is back to 100 percent.

## The shortest vector

The shortest-vector problem (SVP) asks for the shortest nonzero lattice vector. A reduced basis gives it directly in two dimensions: the first reduced vector has length 6.083, the same as the brute-force minimum.

## The crypto picture

Imagine a system whose public key is a bad basis and whose private key is a good one. Anyone can describe the lattice and hide a message as a point near it, but only the holder of the good basis can round back to the exact lattice point. This is the trapdoor idea in early lattice encryption. Falcon (FN-DSA) uses a version of it with a short basis as the secret (module 11).

## The catch: dimension

In two dimensions reduction is easy. In dimension in the hundreds, finding a good basis from a bad one is the hard problem lattice cryptography leans on (module 13 runs LLL on a 15-dimensional toy). LWE, used by ML-KEM, does not need a trapdoor basis; its hardness is stated as a closest-vector problem in a random lattice.

## Educational, not standardized

Two dimensions, no security. The lab shows geometry, not parameters.
