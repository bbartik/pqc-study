# Known-answer tests and validation

**Why this chapter.** "It works" is not enough for cryptography. You need evidence that an implementation computes exactly the function the standard defines, and that is different from evidence that it is secure. This chapter separates the two.

## Known-answer tests

A **known-answer test (KAT)** fixes the inputs, including the random values the standard would normally draw, and checks every output byte against a published value. If a single bit of the algorithm is wrong (an off-by-one in the NTT, a wrong rounding in compression, a hashing order), almost every test fails.

NIST publishes ML-KEM test vectors in its public ACVP-Server repository. [Lab 25](/labs/lab25-acvp-known-answer-tests.html) runs a subset against the from-scratch ML-KEM of lab 11:

| Category | What is checked | Result |
| --- | --- | --- |
| key generation | ek and dk from seeds d, z | 15 of 15 match |
| encapsulation | shared key and ciphertext from ek and m | 15 of 15 match |
| decapsulation | shared key, including 15 vectors with a *modified ciphertext* | 30 of 30 match |
| encapsulation-key check | accept valid keys, reject keys with coefficients ≥ q | 30 of 30 match |
| decapsulation-key check | accept valid keys, reject a modified hash H(ek) | 30 of 30 match |

(These are the counts of the vectors in the repository's subset file, which records the source commit.) Lab 11 was already compared with an independent library in lab 12; this is a comparison against NIST's own vectors.

The modified-ciphertext decapsulation vectors are the interesting ones: they confirm **implicit rejection**, that a tampered ciphertext still yields a key (a pseudorandom one) and no error.

## What a KAT does not show

- It does not show constant-time behaviour (chapter 2). The lab code is not constant-time and passes every vector.
- It does not show resistance to fault or power attacks.
- It does not show the code handles every malformed input; the key checks cover only the cases the standard defines.
- It covers sampled vectors, not every input.

## Validation programs

NIST runs programs for implementations, not for algorithms in the abstract:

- **ACVP** (Automated Cryptographic Validation Protocol) is the protocol labs use to submit and check test vectors for an implementation.
- **CAVP** (Cryptographic Algorithm Validation Program) records that an implementation passed the algorithm tests.
- **CMVP** (Cryptographic Module Validation Program) evaluates a whole module, including its physical and operational security, under FIPS 140-3.

Whether a specific product is validated for ML-KEM, and under which standard version, changes over time. Check NIST's listings rather than relying on any statement in this course.

## Practical checklist when choosing an implementation

1. Does it implement the final standard (FIPS 203, 204, 205), not an earlier submission version?
2. Does it pass the NIST vectors, and is it validated for the module you deploy?
3. Is it written and tested to be constant-time, and by whom was it reviewed?
4. Does it check keys and ciphertexts as the standard requires?
5. Where does its randomness come from?

## Educational, not standardized

The vectors are samples. This module's code is educational and not validated.
