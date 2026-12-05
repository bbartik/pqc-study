# SLH-DSA (FIPS 205): signatures from hashes alone

> **Simplified versus standardized.** [Lab 15](/labs/lab15-hash-based-signatures.html) builds a Winternitz chain scheme and a Merkle tree from SHA-256. That is the core idea behind SLH-DSA, but the lab is **not** SLH-DSA: it has no FORS, no hypertree, no address structure and no randomizer. This page describes the standardized algorithm, FIPS 205, and marks which parts the lab covers.

## Why a second signature family

ML-DSA depends on lattice assumptions. If a lattice attack appeared, every ML-KEM and ML-DSA deployment would be affected together. SLH-DSA (Stateless Hash-Based Digital Signature Algorithm, derived from SPHINCS+) depends only on properties of its hash function, with no algebraic structure to attack. The price is large signatures and slow signing.

## Building block 1: a one-time signature (WOTS+)

You can sign with nothing but a hash function. This is covered in [Lab 15](/labs/lab15-hash-based-signatures.html), where you build it.

- **Secret key:** len random values. **Public key:** each value hashed w − 1 = 15 times (a chain), then all chain ends hashed together.
- **Sign:** hash the message, read it as base-16 digits d_i, and reveal the value at step d_i of chain i.
- **Verify:** hash each revealed value the remaining 15 − d_i steps and compare with the public key.
- **Checksum:** extra digits (the sum of 15 − d_i) stop a forger from raising a digit, because that would lower the checksum and need a chain walked backward.

For SLH-DSA, w = 16, so len1 = 2n digits for the message and len2 = 3 for the checksum, len = 2n + 3. A WOTS+ signature is len·n bytes, for example 35 × 16 = 560 bytes at n = 16.

**It is one-time.** Two signatures with the same key let an attacker combine chain positions and forge. In the lab, after 8 signatures on one key, about 4% of random messages can be forged, and a forgery for a chosen message was found within 30 attempts. Reuse is dangerous.

## Building block 2: many keys under one root (Merkle tree)

Put 2^h′ WOTS+ public keys at the leaves of a binary hash tree. The root is the public key. A signature includes the leaf number, the WOTS+ signature and the h′ sibling hashes on the path to the root. The verifier rebuilds the leaf and walks up. This is the core of the stateful schemes XMSS and LMS, standardized in RFC 8391 and RFC 8554 and approved by NIST in SP 800-208. They need the signer to **never reuse a leaf**, so state must be stored safely, which is hard with backups, clones and virtual machines.

## Building block 3: removing the state

SLH-DSA is stateless. Two ideas make that work.

**A hypertree.** Stack d layers of Merkle trees, each of height h′, for a total height h = d·h′. The bottom layer signs the message; every tree's root is signed by a WOTS+ key in the tree above; the very top root is the public key. Because the structure is so large (2^h leaves), it is never built in full. Subtrees are computed when needed from the secret seed.

**A random leaf per message.** Instead of a counter, the leaf is chosen by hashing the message with a randomizer. With up to 2^64 signatures, different messages could land on the same leaf by chance. A one-time scheme would be unsafe there, so the bottom layer uses FORS.

**FORS (Forest of Random Subsets).** A few-time signature: k Merkle trees of height a. The message digest selects one leaf in each tree. The signature reveals those k secret leaves and their authentication paths. Using a leaf pair twice is not fatal but weakens security gradually, which is acceptable because FORS keys are used rarely.

### Signature structure

SLH-DSA signature = randomizer R (n bytes) ‖ FORS signature (k(1 + a)·n bytes) ‖ hypertree signature ((h + d·len)·n bytes).

Total size = (1 + k(1 + a) + h + d·(2n + 3))·n.

## Parameter sets

SLH-DSA defines 12 sets: six with SHAKE256 and six with SHA2, each in a small ("s") and a fast ("f") form. The "s" sets give the smallest signatures and slowest signing; the "f" sets sign much faster but the signature is larger. All use w = 16.

| Set | Category | n | h | d | h′ | a | k | Public key | Signature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 128s | 1 | 16 | 63 | 7 | 9 | 12 | 14 | 32 B | 7,856 B |
| 128f | 1 | 16 | 66 | 22 | 3 | 6 | 33 | 32 B | 17,088 B |
| 192s | 3 | 24 | 63 | 7 | 9 | 14 | 17 | 48 B | 16,224 B |
| 192f | 3 | 24 | 66 | 22 | 3 | 8 | 33 | 48 B | 35,664 B |
| 256s | 5 | 32 | 64 | 8 | 8 | 14 | 22 | 64 B | 29,792 B |
| 256f | 5 | 32 | 68 | 17 | 4 | 9 | 35 | 64 B | 49,856 B |

The public key is 2n bytes and the private key is 4n bytes. [Lab 15](/labs/lab15-hash-based-signatures.html) computes every signature size above from the formula, and its test checks them.

### Worked size check: SLH-DSA-128s

- Randomizer: 16 bytes
- FORS: 14 × (1 + 12) × 16 = 2,912 bytes
- Hypertree: (63 + 7 × 35) × 16 = 4,928 bytes
- Total: 16 + 2,912 + 4,928 = **7,856 bytes** ✓

## Limits

- Each key is designed for at most 2^64 signatures. That is far beyond practical use, but the limit is part of the security argument.
- Signing is slow compared with ML-DSA, especially for the "s" sets. Verification is faster but still heavier than ML-DSA.
- Signatures of 8 to 50 kilobytes do not fit in many protocols without rework: constrained links, certificate chains and small embedded flash.
- Hash-based security depends on the hash function. The standard offers SHAKE and SHA2 instantiations so deployments can pick the one their hardware supports.

## Where it fits

Roots of trust, long-lived firmware and boot signing, and code-signing roots, where signatures are rare, size is tolerable and an assumption different from lattices is worth the cost. It is a poor fit for signing every TLS handshake. Planning rule: SLH-DSA is the hedge against a lattice break, not the default.

## Check yourself

1. Why must a WOTS+ key sign only one message?
2. Why does SLH-DSA use FORS instead of WOTS+ at the bottom?
3. Compute the SLH-DSA-192s signature size from the formula.

Answers: (1) two signatures expose more chain positions, letting an attacker forge other messages; (2) the leaf is picked pseudo-randomly, so two messages can share a leaf, and FORS tolerates that, degrading gracefully; (3) (1 + 17×15 + 63 + 7×51) × 24 = 16,224 bytes.

Source: [FIPS 205](https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.205.pdf).
