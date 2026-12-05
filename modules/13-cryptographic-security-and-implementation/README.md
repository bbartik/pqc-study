# Module 13: Cryptographic Security and Implementation

**Status:** Complete  
**Estimated study time:** 8 to 10 hours

## Why this module

A correct algorithm can still be broken by its implementation. This module covers attacks on the lattice problem (lattice reduction), timing side channels, randomness failures, known-answer tests against NIST vectors, and what validation does and does not mean.

## Prerequisites

- Module 5 (lattices)
- Module 10 (ML-KEM)

## Concepts

- Lattice reduction (LLL) and why noise defeats it
- Timing side channels and constant-time code
- Randomness: where it is consumed and what repeats break
- Known-answer tests and NIST ACVP vectors
- Key checks and implicit rejection as input validation
- CAVP, CMVP and what validation covers

## Reading order

1. [Lattice reduction and attacks on LWE](/modules/13-cryptographic-security-and-implementation/ch-01-lattice-reduction-and-attacks.html)
2. [Side channels and constant-time code](/modules/13-cryptographic-security-and-implementation/ch-02-side-channels-and-constant-time.html)
3. [Randomness, reuse and misuse](/modules/13-cryptographic-security-and-implementation/ch-03-randomness-and-misuse.html)
4. [Known-answer tests and validation](/modules/13-cryptographic-security-and-implementation/ch-04-known-answer-tests-and-validation.html)

Then read [Theory](theory.html) for the summary, work through [Worked examples](worked-examples.html), do the [Exercises](exercises.html), and check [References](references.html).

## Labs

Each lab is educational and **not for production**. Run from the repository root:

```
cd modules/13-cryptographic-security-and-implementation/labs
python3 lab23_lll_and_lwe_attack.py
python3 lab24_timing_side_channel.py
python3 lab25_acvp_known_answer_tests.py
```

- [Lab 23: Lattice reduction (LLL) from scratch, and an attack on toy LWE](/labs/lab23-lll-and-lwe-attack.html)
- [Lab 24: A timing side channel, simulated, and the constant-time fix](/labs/lab24-timing-side-channel.html)
- [Lab 25: Known-answer tests against NIST ACVP vectors, and ML-KEM input validation](/labs/lab25-acvp-known-answer-tests.html)

Tests: `python3 -m pytest modules/13-cryptographic-security-and-implementation/tests`. Every lab prints fixed output (fixed seeds) that the tests compare against its docstring.

## Completion criteria

- [ ] You can explain why LLL breaks the toy LWE instance and why enough noise defeats it.
- [ ] You can recover a secret from a naive comparison's step count and fix the leak.
- [ ] You can say which random inputs ML-KEM and ML-DSA consume and what a repeat does.
- [ ] You can run the NIST ML-KEM vectors against the lab 11 code and explain the modified-ciphertext cases.
- [ ] You can say what passing known-answer tests does not prove.
- [ ] Labs 23 to 25 run and their tests pass.

## Navigation

Previous: [Module 12: PQC Protocol Integration](/modules/12-pqc-protocol-integration/)  
Next: End of the curriculum  
[All modules](/modules/)
