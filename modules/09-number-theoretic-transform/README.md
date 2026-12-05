# Module 9: Number Theoretic Transform

**Status:** Complete  
**Estimated study time:** 5 to 6 hours

## Why this module

The NTT turns the O(n^2) polynomial multiplication of Module 6 into O(n log n), and is the reason ML-KEM and ML-DSA are fast. This module explains why it works and builds one from scratch.

## Prerequisites

- Modules 1 and 6

## Concepts

- Evaluation, pointwise multiplication and interpolation
- Roots of unity mod q
- The negacyclic transform and the twist
- Which primes allow a complete transform
- The ML-KEM incomplete NTT (zeta = 17)

## Reading order

1. [Roots of unity, evaluation and interpolation](/modules/09-number-theoretic-transform/ch-02-roots-of-unity-and-evaluation.html)
2. [The Number Theoretic Transform](/kem/03-ntt.html)

Then read [Theory](theory.html) for the summary, work through [Worked examples](worked-examples.html), do the [Exercises](exercises.html), and check [References](references.html).

## Labs

Each lab is educational and **not for production**. Run from the repository root:

```
cd modules/09-number-theoretic-transform/labs
python3 lab30_ntt_from_scratch.py
```

- [Lab 30: The Number Theoretic Transform from scratch, and why ML-KEM's is incomplete](/labs/lab30-ntt-from-scratch.html)

Tests: `python3 -m pytest modules/09-number-theoretic-transform/tests`. Every lab prints fixed output (fixed seeds) that the tests compare against its docstring.

## Completion criteria

- [ ] You can explain evaluation, pointwise multiplication and interpolation as a multiplication method.
- [ ] You can find a primitive 2n-th root of unity mod q and say when none exists.
- [ ] You can say why ML-KEM's NTT stops one layer early.
- [ ] Lab 30 runs, matches schoolbook multiplication, and its tests pass.

## Navigation

Previous: [Module 8: Module-LWE](/modules/08-module-lwe/)  
Next: [Module 10: ML-KEM](/modules/10-ml-kem/)  
[All modules](/modules/)
