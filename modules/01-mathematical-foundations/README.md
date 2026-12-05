# Module 1: Mathematical Foundations

**Status:** Complete  
**Estimated study time:** 8 to 10 hours

## Why this module

Every later module computes with integers modulo q, vectors and matrices. This module builds exactly those tools, with numbers small enough to check by hand, including the primes, inverses and fast exponentiation that reappear in the NTT and in classical cryptography.

## Prerequisites

- Arithmetic and basic algebra
- Reading simple Python

## Concepts

- Modular arithmetic and the clock picture
- Vectors, matrices, dot products
- Transpose and why orientation is a convention
- Linear systems and Gaussian elimination, with and without errors
- Primes, the extended Euclidean algorithm and modular inverses
- Square-and-multiply and Fermat's little theorem

## Reading order

1. [Modular arithmetic](/math/01-modular-arithmetic.html)
2. [Vectors, matrices and dot products](/math/02-vectors-and-matrices.html)
3. [Matrix transpose and why orientation is only a convention](/math/03-transpose-and-orientation.html)
4. [Linear systems and Gaussian elimination](/math/04-linear-systems.html)
5. [Primes, inverses and fast exponentiation](/modules/01-mathematical-foundations/ch-05-primes-inverses-and-exponentiation.html)

Then read [Theory](theory.html) for the summary, work through [Worked examples](worked-examples.html), do the [Exercises](exercises.html), and check [References](references.html).

## Labs

Each lab is educational and **not for production**. Run from the repository root:

```
cd modules/01-mathematical-foundations/labs
python3 lab01_modular_arithmetic.py
python3 lab02_matrix_vector.py
python3 lab03_gaussian_elimination.py
python3 lab26_primes_inverses_exponentiation.py
```

- [Lab 1: Modular arithmetic](/labs/lab01-modular-arithmetic.html)
- [Lab 2: Vectors, matrices, dot products and transposes](/labs/lab02-matrix-vector.html)
- [Lab 3: Linear systems and Gaussian elimination, with and without errors](/labs/lab03-gaussian-elimination.html)
- [Lab 26: Primes, the extended Euclidean algorithm, and fast modular exponentiation](/labs/lab26-primes-inverses-exponentiation.html)

Tests: `python3 -m pytest modules/01-mathematical-foundations/tests`. Every lab prints fixed output (fixed seeds) that the tests compare against its docstring.

## Completion criteria

- [ ] You can reduce, add and multiply modulo a small q by hand and say what a residue class is.
- [ ] You can multiply a matrix by a vector and explain what each entry is.
- [ ] You can solve a small linear system mod p and explain why a few small errors break the method.
- [ ] You can compute 17 inverse modulo 3329 with the Euclidean steps and check it.
- [ ] You can say why exponentiation needs only about log2(e) multiplications.
- [ ] Labs 1 to 3 and 26 run and you can change their parameters and predict the result.

## Navigation

Previous: Start of the curriculum  
Next: [Module 2: Classical Cryptography](/modules/02-classical-cryptography/)  
[All modules](/modules/)
