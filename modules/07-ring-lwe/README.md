# Module 7: Ring-LWE

**Status:** Complete  
**Estimated study time:** 4 to 5 hours

## Why this module

Ring-LWE puts the LWE equations over a polynomial ring, shrinking keys and speeding up multiplication. Module-LWE, used by ML-KEM and ML-DSA, sits between plain LWE and Ring-LWE.

## Prerequisites

- Modules 3 and 6

## Concepts

- Standard, Ring and Module LWE side by side
- A ring element as a negacyclic matrix
- A working Ring-LWE scheme
- Why structure shrinks keys
- The cost of structure (assumptions about ideal lattices)

## Reading order

1. [Standard LWE, Ring-LWE and Module-LWE](/kem/01-standard-ring-module-lwe.html)
2. [A Ring-LWE scheme in one polynomial](/modules/07-ring-lwe/ch-02-a-ring-lwe-scheme.html)

Then read [Theory](theory.html) for the summary, work through [Worked examples](worked-examples.html), do the [Exercises](exercises.html), and check [References](references.html).

## Labs

Each lab is educational and **not for production**. Run from the repository root:

```
cd modules/07-ring-lwe/labs
python3 lab29_ring_lwe_toy.py
```

- [Lab 29: A toy Ring-LWE encryption, and the matrix hidden inside a ring element](/labs/lab29-ring-lwe-toy.html)

Tests: `python3 -m pytest modules/07-ring-lwe/tests`. Every lab prints fixed output (fixed seeds) that the tests compare against its docstring.

## Completion criteria

- [ ] You can compare the three variants by key size and structure.
- [ ] You can write the negacyclic matrix of a small polynomial and say why its entries wrap with a minus sign.
- [ ] You can encrypt and decrypt with the toy Ring-LWE scheme and say where the noise comes from.
- [ ] Lab 29 runs and its tests pass.

## Navigation

Previous: [Module 6: Polynomial Arithmetic](/modules/06-polynomial-arithmetic/)  
Next: [Module 8: Module-LWE](/modules/08-module-lwe/)  
[All modules](/modules/)
