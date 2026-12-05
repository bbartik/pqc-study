# Module 10: ML-KEM

**Status:** Complete  
**Estimated study time:** 8 to 10 hours

## Why this module

This module assembles everything into FIPS 203: parameters, compression, SHA-3, the Fujisaki-Okamoto transform and implicit rejection, with a from-scratch implementation checked against an independent one.

## Prerequisites

- Modules 3, 6, 8 and 9

## Concepts

- Parameter sets ML-KEM-512, 768, 1024
- Noise and ciphertext compression
- SHA-3 and SHAKE as building blocks
- The Fujisaki-Okamoto transform and implicit rejection
- Mapping tutorial notation to FIPS 203

## Reading order

1. [ML-KEM parameter sets, noise and ciphertext compression](/kem/04-parameters-noise-compression.html)
2. [SHA-3, SHAKE, the Fujisaki-Okamoto transform and implicit rejection](/kem/05-hashing-fo-implicit-rejection.html)
3. [Notation map: tutorial to FIPS 203](/kem/06-notation-map.html)

Then read [Theory](theory.html) for the summary, work through [Worked examples](worked-examples.html), do the [Exercises](exercises.html), and check [References](references.html).

## Labs

Each lab is educational and **not for production**. Run from the repository root:

```
cd modules/10-ml-kem/labs
python3 lab11_mlkem_internals.py
python3 lab12_compare_with_reference.py
```

- [Lab 11: ML-KEM internals, written from FIPS 203](/labs/lab11-mlkem-internals.html)
- [Lab 12: Compare lab 11 with an independent ML-KEM implementation](/labs/lab12-compare-with-reference.html)

Tests: `python3 -m pytest modules/10-ml-kem/tests`. Every lab prints fixed output (fixed seeds) that the tests compare against its docstring.

## Completion criteria

- [ ] You can state q = 3329, n = 256 and the three (k, eta1, eta2, du, dv) sets.
- [ ] You can explain why implicit rejection returns a pseudorandom key instead of an error.
- [ ] Lab 11 runs and Lab 12 agrees with an independent implementation.

## Navigation

Previous: [Module 9: Number Theoretic Transform](/modules/09-number-theoretic-transform/)  
Next: [Module 11: Post-Quantum Digital Signatures](/modules/11-post-quantum-digital-signatures/)  
[All modules](/modules/)
