# Module 11: Post-Quantum Digital Signatures

**Status:** Complete  
**Estimated study time:** 10 to 12 hours

## Why this module

Signatures use different hard problems and a different design (Fiat-Shamir with aborts, hash trees, NTRU lattices). This module covers SIS, ML-DSA, SLH-DSA, FN-DSA and the code-based KEM HQC, then ties them into one map.

## Prerequisites

- Modules 3, 6 and 10 (recommended)

## Concepts

- SIS and Ajtai's hash
- Fiat-Shamir with aborts and rejection sampling
- ML-DSA (FIPS 204)
- SLH-DSA (FIPS 205)
- FN-DSA (draft FIPS 206)
- HQC (code-based KEM)

## Reading order

1. [SIS: finding short vectors](/sigs/01-sis.html)
2. [Fiat-Shamir with aborts](/sigs/02-fiat-shamir-aborts.html)
3. [ML-DSA (FIPS 204): the standardized algorithm](/sigs/03-ml-dsa.html)
4. [SLH-DSA (FIPS 205): signatures from hashes alone](/sigs/04-slh-dsa.html)
5. [FN-DSA (FIPS 206 draft): compact lattice signatures](/sigs/05-fn-dsa.html)
6. [HQC: a code-based backup KEM](/sigs/06-hqc.html)
7. [The whole map: from the hard problems to the five algorithms](/sigs/07-the-whole-map.html)

Then read [Theory](theory.html) for the summary, work through [Worked examples](worked-examples.html), do the [Exercises](exercises.html), and check [References](references.html).

## Labs

Each lab is educational and **not for production**. Run from the repository root:

```
cd modules/11-post-quantum-digital-signatures/labs
python3 lab13_sis_toy.py
python3 lab14_toy_lattice_signature.py
python3 lab15_hash_based_signatures.py
```

- [Lab 13: The Short Integer Solution (SIS) problem on a toy matrix](/labs/lab13-sis-toy.html)
- [Lab 14: A toy lattice signature with rejection sampling (ML-DSA mechanics, simplified)](/labs/lab14-toy-lattice-signature.html)
- [Lab 15: Hash-based signatures from scratch: WOTS+ style chains and a Merkle tree](/labs/lab15-hash-based-signatures.html)

Tests: `python3 -m pytest modules/11-post-quantum-digital-signatures/tests`. Every lab prints fixed output (fixed seeds) that the tests compare against its docstring.

## Completion criteria

- [ ] You can explain why rejection sampling makes a signature independent of the secret.
- [ ] You can derive an ML-DSA public key and signature size from its parameters.
- [ ] You can explain how WOTS+, Merkle trees and FORS combine in SLH-DSA.
- [ ] Labs 13 to 15 run.

## Navigation

Previous: [Module 10: ML-KEM](/modules/10-ml-kem/)  
Next: [Module 12: PQC Protocol Integration](/modules/12-pqc-protocol-integration/)  
[All modules](/modules/)
