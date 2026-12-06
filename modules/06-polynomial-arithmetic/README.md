# Module 6: Polynomial Arithmetic

**Status:** Complete  
**Estimated study time:** 5 to 6 hours

## Why this module

ML-KEM and ML-DSA do not compute with integer vectors but with polynomials modulo x^256 + 1. This module builds that arithmetic from scratch.

## Prerequisites

- Modules 1 and 3

## Concepts

- Adding and multiplying polynomials
- Polynomial rings and reduction modulo x^n + 1
- Negacyclic wraparound: x^n = -1
- Schoolbook multiplication and its O(n^2) cost

## Reading order

1. [Why rings? From a big matrix to one polynomial](/math/01-why-rings-from-a-matrix-to-a-polynomial.html)
2. [Polynomial multiplication and the ring x^256 + 1](/kem/02-polynomial-multiplication.html)
3. [Polynomial arithmetic](/math/05-polynomial-arithmetic.html)
4. [Polynomial rings and modular polynomial reduction](/math/06-polynomial-rings.html)

Then read [Theory](theory.html) for the summary, work through [Worked examples](worked-examples.html), do the [Exercises](exercises.html), and check [References](references.html).

## Labs

Each lab is educational and **not for production**. Run from the repository root:

```
cd modules/06-polynomial-arithmetic/labs
python3 lab09_polynomial_arithmetic.py
```

- [Lab 9: Polynomial arithmetic in Z_q[x]/(x^n + 1)](/labs/lab09-polynomial-arithmetic.html)

Tests: `python3 -m pytest modules/06-polynomial-arithmetic/tests`. Every lab prints fixed output (fixed seeds) that the tests compare against its docstring.

## Completion criteria

- [ ] You can multiply two small polynomials and reduce modulo x^4 + 1 by hand.
- [ ] You can explain why x^n = -1 makes the reduction a sign flip.
- [ ] Lab 9 runs and you can count the multiplications it uses.

## Navigation

Previous: [Module 5: Lattice Foundations](/modules/05-lattice-foundations/)  
Next: [Module 7: Ring-LWE](/modules/07-ring-lwe/)  
[All modules](/modules/)
