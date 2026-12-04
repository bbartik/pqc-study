# SIS: finding short vectors

> **Educational simplification.** The numbers here are tiny so you can check them by hand. [Lab 13](/labs/lab13-sis-toy.html) runs the same ideas in code. Real parameters are hundreds of times larger, and real security comes from lattice cryptanalysis, not from these toy searches.

The KEM side of this course is built on Learning With Errors (LWE). The signature side is built on its sibling, the **Short Integer Solution** problem (SIS). Both start from the same kind of matrix A. They ask for different things.

## The problem

Given a matrix A with n rows and m columns, entries mod q, find a **nonzero** integer vector z such that

**A z = 0 (mod q)** and every entry of z is small (say |z_i| ≤ 1).

There is no secret and no noise. Without the word "small" this is easy. The vector (q, 0, …, 0) works, and so does anything Gaussian elimination gives you ([linear systems](/math/04-linear-systems.html)). Smallness is the whole difficulty.

### Worked example

Take q = 11 and

```
A = | 3  9  8  2  5 |
    | 9  7 10  9  1 |
```

Try z = (−1, 0, 1, 0, −1). Row by row:

- Row 1: 3·(−1) + 9·0 + 8·1 + 2·0 + 5·(−1) = −3 + 8 − 5 = 0
- Row 2: 9·(−1) + 7·0 + 10·1 + 9·0 + 1·(−1) = −9 + 10 − 1 = 0

Both rows are 0 mod 11, so z is a solution with every entry in {−1, 0, 1}. Searching all 3⁵ = 243 vectors shows these are the only two nonzero solutions with entries in {−1, 0, 1}: z and its negative.

For five columns that search is instant. The cost is 3^m candidates, which for m = 256 is about 10^122. Smarter lattice algorithms do far better than brute force, and they set the real security level.

## The lattice view

All the z with A z = 0 (mod q) form a lattice. It always contains q times every unit vector, because A (q·e_i) = 0 mod q. SIS asks for a short nonzero vector in that lattice. Short-vector problems are the same family of hard problems as in the [lattice introduction](/math/07-lattices.html).

## SIS versus LWE

| | LWE | SIS |
| --- | --- | --- |
| Given | A and b = sA + e | A only |
| Goal | Recover s, or tell b from random | Find a short z with A z = 0 |
| Secret | Yes (s) | None |
| Noise | Yes (e) | None |
| Used for | Encryption and key exchange (ML-KEM) | Collision resistance and signature forgery resistance (ML-DSA) |

They are two views of the same geometry. Both reduce, in theory, from worst-case lattice problems, with the usual caveat: those reductions are asymptotic. Concrete parameters are chosen from the best known attacks, using lattice estimators.

## Ajtai's hash: SIS as collision resistance

Define h(x) = A x mod q for x with entries 0 or 1. If 2^m is larger than q^n, the function **compresses**: more inputs than outputs, so collisions must exist (the pigeonhole principle).

A collision x ≠ x′ with A x = A x′ gives z = x − x′. Its entries are in {−1, 0, 1} and A z = 0. So a collision *is* a short SIS solution. Finding collisions is as hard as solving SIS.

In [Lab 13](/labs/lab13-sis-toy.html), n = 2, q = 32, m = 12: 4,096 inputs go into only 32² = 1,024 outputs, and the lab finds a collision instantly. At m = 11 the pigeonhole argument already guarantees one, since 2^11 = 2,048 > 1,024.

## Ring-SIS and Module-SIS

Exactly as with LWE, you can replace the integers in A by polynomials in R_q = Z_q[x]/(x^n + 1) ([polynomial rings](/math/06-polynomial-rings.html)):

- **Ring-SIS:** A is a single row of ring elements.
- **Module-SIS:** A is a k × l matrix of ring elements. ML-DSA uses this form, with 256-coefficient polynomials.

The structure makes keys and signatures small. It also assumes that the extra structure does not help an attacker. No attack exploiting it is known for the parameters in the standards.

## Why signatures need SIS

An ML-DSA public key contains a matrix A (regenerated from a seed) and a vector t close to A s1. A forger who wants to sign a new message must produce a short response z that passes verification. In the security argument, a successful forgery gives a short vector that solves an SIS-type problem on a matrix built from A and t. The published proof uses Module-LWE (so the key looks random), Module-SIS, and a closely related "self-target" variant. The proof is in the random oracle model, and the standard's authors chose parameters conservatively on top of it.

You will see exactly how z is built, and why it must be short, in the [next chapter](/sigs/02-fiat-shamir-aborts.html).

## Check yourself

1. Why is z = (q, 0, …, 0) not an SIS solution in practice?
2. Why does making m larger make SIS easier to solve?
3. A collision in Ajtai's hash gives z = x − x′. What are the possible entries of z?

Answers: (1) it is not short; (2) more columns mean more candidate combinations, so short solutions become more plentiful; (3) −1, 0 or 1.
