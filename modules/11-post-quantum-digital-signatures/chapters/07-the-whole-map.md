# The whole map: from the hard problems to the five algorithms

This page ties the course together. Each NIST post-quantum algorithm sits on one hard problem. Knowing which one tells you what a future attack would break and what would survive.

## The chain, drawn out

| Hard problem | Structured version | Algorithm | Job |
| --- | --- | --- | --- |
| Learning With Errors (LWE) | Ring-LWE, then Module-LWE | **ML-KEM** (FIPS 203) | Key establishment |
| Short Integer Solution (SIS) | Ring-SIS, then Module-SIS (plus Module-LWE for the key) | **ML-DSA** (FIPS 204) | Signatures |
| Short vectors in NTRU lattices (an SIS-style problem) | NTRU lattice | **FN-DSA** (FIPS 206, draft) | Compact signatures |
| Hash function security only | Merkle trees, WOTS+, FORS | **SLH-DSA** (FIPS 205) | Conservative signatures |
| Decoding random quasi-cyclic codes | Quasi-cyclic codes | **HQC** (FIPS 207, not yet published) | Backup key establishment |

Read the first two rows as two halves of lattice cryptography: LWE hides a secret behind noise, SIS asks for a short kernel vector. Both begin with a matrix A, as the [LWE tutorial](/lwe/) and the [SIS chapter](/sigs/01-sis.html) showed. Both gain speed and compactness by moving from plain integers to rings and then modules.

## Two lattice dependencies, two independent fallbacks

- If **lattices** are weakened, ML-KEM, ML-DSA and FN-DSA are all affected. The fallbacks are **HQC** for key establishment and **SLH-DSA** for signatures.
- If **hash functions** are weakened, SLH-DSA is affected, but so is nearly everything else in a handshake, including HKDF and the transcript hash.
- If **codes** are weakened, only HQC is affected.

That is why the standards include algorithms from three different families. It is also why designs should treat the algorithm as a negotiated parameter and not hard-code one.

## Sizes at a glance

| Algorithm | Public key / encapsulation key | Ciphertext or signature |
| --- | --- | --- |
| X25519 (classical) | 32 B | 32 B |
| ML-KEM-768 | 1,184 B | 1,088 B |
| HQC-1 (IETF draft sizes) | 2,241 B | 4,433 B |
| Ed25519 (classical) | 32 B | 64 B |
| ML-DSA-44 | 1,312 B | 2,420 B |
| ML-DSA-65 | 1,952 B | 3,309 B |
| FN-DSA-512 (Falcon spec) | 897 B | 666 B |
| SLH-DSA-128s | 32 B | 7,856 B |
| SLH-DSA-128f | 32 B | 17,088 B |

## Choosing

| Need | Default | Hedge or special case |
| --- | --- | --- |
| Key establishment in TLS, IPsec, SSH | ML-KEM-768, usually hybrid with X25519 | HQC later, as a second family |
| General signatures, certificates, code signing | ML-DSA | FN-DSA if size dominates and it becomes final |
| Roots of trust, firmware, long-lived keys | ML-DSA or stateful LMS/XMSS where state is controlled | SLH-DSA for assumption diversity |
| Constrained links | Measure first | FN-DSA verification, or avoid signatures in the exchange |

## What the labs let you verify yourself

| Claim | Where you can check it |
| --- | --- |
| A collision in a compressing linear hash is an SIS solution | [Lab 13](/labs/lab13-sis-toy.html) |
| Rejection sampling needs about 4.25 attempts for ML-DSA-44 | [Lab 14](/labs/lab14-toy-lattice-signature.html) predicts 4.30 |
| A too-small mask leaks the secret | Lab 14, `leak_demo` |
| One-time keys must not be reused | [Lab 15](/labs/lab15-hash-based-signatures.html) |
| SLH-DSA signature sizes follow a simple formula | Lab 15, checked against all six sizes |

The key-establishment side has the equivalent labs 1 to 12, ending with a full ML-KEM implementation checked against a reference.

## Check yourself

1. Which two NIST algorithms depend on SIS-type problems?
2. If lattice problems were broken tomorrow, which algorithms would you reach for?
3. Why is the hash-based signature the "conservative" choice and also the largest?

Answers: (1) ML-DSA and FN-DSA; (2) HQC for key establishment and SLH-DSA for signatures; (3) it needs no assumption beyond the hash function, and the price of that is a tree of hash values in every signature.
