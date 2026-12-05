# Module 8: Module-LWE

**Status:** Complete (toy scheme); expansion planned  
**Estimated study time:** 3 hours

## Why this module

Module-LWE is the exact structure of ML-KEM and ML-DSA. This module builds a small encryption scheme with it, using column vectors as FIPS 203 does.

## Prerequisites

- Modules 3, 6 and 7

## Concepts

- Vectors and matrices of polynomials
- Module rank k
- Two extra noise terms in the ciphertext
- Encoding a whole byte in one ciphertext

## Reading order

See the Theory page.

## Labs

Each lab is educational and **not for production**. Run from the repository root:

```
cd modules/08-module-lwe/labs
python3 lab10_module_lwe.py
```

- [Lab 10: A toy Module-LWE encryption](/labs/lab10-module-lwe.html)

Tests: `python3 -m pytest modules/08-module-lwe/tests`. Every lab prints fixed output (fixed seeds) that the tests compare against its docstring.

## Completion criteria

- [ ] You can write the Module-LWE equations u = A^T r + e1 and v = b^T r + e2 + m'.
- [ ] You can explain the residual noise e^T r + e2 - s^T e1.
- [ ] Lab 10 runs and you can predict how sizes change with k.

## Navigation

Previous: [Module 7: Ring-LWE](/modules/07-ring-lwe/)  
Next: [Module 9: Number Theoretic Transform](/modules/09-number-theoretic-transform/)  
[All modules](/modules/)
