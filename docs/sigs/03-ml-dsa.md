# ML-DSA (FIPS 204): the standardized algorithm

> **Simplified versus standardized.** The previous chapter and [Lab 14](/labs/lab14-toy-lattice-signature.html) are simplified teaching versions. This page describes the standardized algorithm, FIPS 204, and says so when it points out what the lab leaves out. Parameter values come from the FIPS 204 text. This is an overview for understanding, not an implementation guide.

## What it is

ML-DSA (Module-Lattice-Based Digital Signature Algorithm) is the NIST general-purpose signature standard, derived from CRYSTALS-Dilithium. It is the signature counterpart of ML-KEM: both work over the same kind of ring and both rely on Module-LWE, with ML-DSA also relying on Module-SIS ([SIS chapter](/sigs/01-sis.html)).

## Common constants

| Constant | Value | Note |
| --- | --- | --- |
| q | 8,380,417 = 2²³ − 2¹³ + 1 | Not the ML-KEM modulus (3,329) |
| Ring | Z_q[x]/(x²⁵⁶ + 1) | Same ring shape as ML-KEM, different q |
| d | 13 | Number of low bits dropped from t |
| NTT | Complete 256-point NTT | Works because q ≡ 1 mod 512; the root of unity is 1753. ML-KEM's q does not allow this, so its NTT is "incomplete" |

## Parameter sets

| | ML-DSA-44 | ML-DSA-65 | ML-DSA-87 |
| --- | --- | --- | --- |
| Security category | 2 | 3 | 5 |
| (k, l) rows and columns of A | (4, 4) | (6, 5) | (8, 7) |
| η (secret coefficient bound) | 2 | 4 | 2 |
| τ (nonzero entries in the challenge) | 39 | 49 | 60 |
| β = τ·η | 78 | 196 | 120 |
| γ₁ (mask range) | 2¹⁷ | 2¹⁹ | 2¹⁹ |
| γ₂ (low-order rounding range) | (q − 1)/88 | (q − 1)/32 | (q − 1)/32 |
| ω (maximum hint ones) | 80 | 55 | 75 |
| λ (collision strength, bits) | 128 | 192 | 256 |
| Expected signing attempts | 4.25 | 5.1 | 3.85 |
| Public key | 1,312 B | 1,952 B | 2,592 B |
| Private key | 2,560 B | 4,032 B | 4,896 B |
| Signature | 2,420 B | 3,309 B | 4,627 B |

Compare with classical signatures: an Ed25519 signature is 64 bytes and an ECDSA P-256 signature is 64 to 72 bytes depending on encoding. ML-DSA-44 is about 35 to 40 times larger. That is the main deployment cost.

## The algorithms

### Key generation

1. Draw a random 32-byte seed ξ and expand it into three seeds: ρ (for A), ρ′ (for the secrets) and K (a signing key).
2. Expand ρ into the k × l matrix A (public, regenerated, never sent).
3. Sample short secrets s1 (l polynomials) and s2 (k polynomials) with coefficients in [−η, η].
4. Compute t = A·s1 + s2.
5. **Power2Round.** Split every coefficient of t as t = t1·2¹³ + t0 with t0 small. The public key carries only t1 (10 bits per coefficient). The low part t0 stays in the private key.
6. Public key pk = ρ ‖ t1. Compute tr = SHAKE256(pk, 64 bytes). Private key = ρ, K, tr, s1, s2, t0.

Public key size check for ML-DSA-44: 32 + 32·4·10 = 1,312 bytes. ✓

### Signing

1. Form the message representative M′ (see below), then μ = SHAKE256(tr ‖ M′, 64 bytes).
2. Pick 32 bytes of randomness rnd (hedged mode, the default) and derive ρ″ from K, rnd and μ.
3. **Loop** with counter κ:
   - Expand a mask y of l polynomials with coefficients in a window of size 2γ₁ (ExpandMask).
   - w = A·y. w1 = HighBits(w).
   - c̃ = SHAKE256(μ ‖ w1, λ/4 bytes). c = SampleInBall(c̃): a polynomial with τ coefficients ±1 and the rest 0.
   - z = y + c·s1. r0 = LowBits(w − c·s2).
   - **Reject** (start over) if ‖z‖∞ ≥ γ₁ − β or ‖r0‖∞ ≥ γ₂ − β.
   - **Hint.** Because the public key has only t1, the verifier cannot form w − c·s2 exactly. The signer computes a hint vector h recording where the dropped low bits of t would change the high bits. **Reject** if ‖c·t0‖∞ ≥ γ₂ or the hint has more than ω ones.
4. Signature = c̃ ‖ z ‖ h (encoded).

### Verification

1. Check ‖z‖∞ < γ₁ − β and that h has at most ω ones.
2. Recompute A, tr, μ and c from the signature.
3. w′ = A·z − c·t1·2¹³. Apply UseHint(h, w′) to get w1′.
4. Accept if SHAKE256(μ ‖ w1′) equals c̃.

Verification costs one matrix-vector product and a hash. It is fast. Signing is slower because of the repeated attempts.

## Signature size, piece by piece

ML-DSA-44: c̃ is λ/4 = 32 bytes. z has l = 4 polynomials of 256 coefficients, each coded in 1 + 17 = 18 bits: 32·4·18 = 2,304 bytes. The hint takes ω + k = 84 bytes. Total 32 + 2,304 + 84 = **2,420 bytes**. ✓

## Context strings and pre-hashing

FIPS 204 does not sign the raw message. It signs M′, which prepends a one-byte mode flag and a context string of up to 255 bytes, then the message. The context lets an application separate its signatures from any other use of the same key. "Pure" ML-DSA signs M′ built from the message itself. HashML-DSA signs a digest of the message plus an identifier of the hash function, for cases where the message is too large or must be hashed elsewhere. Pure and pre-hash signatures are different and do not verify as each other.

## Randomness: hedged by default

By default the signer mixes 32 fresh random bytes (rnd) into the mask derivation. FIPS 204 also defines a deterministic variant that sets rnd to all zeros. The hedged form is the default because it makes fault attacks and some side-channel attacks harder: if the randomness is poor, the signature is still protected by the key-derived part.

## What the lab leaves out

| Feature | Lab 14 | FIPS 204 |
| --- | --- | --- |
| Ring size | n = 16 | n = 256 |
| Modulus | 8,380,417 | 8,380,417 |
| Public key | Full t | t1 only (Power2Round, d = 13) |
| Hint vector | None | Yes, at most ω ones |
| NTT | Schoolbook multiplication | Complete 256-point NTT |
| Challenge | Same SampleInBall shape, n = 16 | n = 256, τ = 39, 49 or 60 |
| Message handling | Hash of key and message | μ from tr and M′ with context string |
| Randomness | Derived from the key and message | Hedged by default, deterministic option |
| Encoding | Python lists | Exact bit packing |
| Side channels | None considered | Required of any real implementation |

## Implementation cautions

- The rejection loop uses values that depend on the secret key. Attempts that are rejected must not be exposed through timing, caches or faults. FIPS 204 specifies the algorithm; as far as I could find, its text does not set a constant-time requirement, so that duty falls on the implementation and on validation of the module.
- Use a validated library. Do not use [Lab 14](/labs/lab14-toy-lattice-signature.html), which is slow, not constant-time and not the standardized algorithm.
- Domain separation matters. Decide on a context string for each application and keep it fixed.

## Where it appears

TLS 1.3 certificates and CertificateVerify, X.509 certificates, code signing and firmware signing all use signatures. The size is the main pain point: a certificate chain with several ML-DSA signatures and public keys adds several kilobytes to a handshake. See the [protocol chapters](/protocols/) and the [guide](/guide/) for planning advice.

## Check yourself

1. Why does ML-DSA have a complete NTT while ML-KEM has an incomplete one?
2. What are the two reasons a signing attempt is rejected, plus the extra hint-related checks?
3. Why is the public key only 1,312 bytes for ML-DSA-44?

Answers: (1) q = 8,380,417 ≡ 1 mod 512 has a 512th root of unity, while 3,329 does not; (2) z too large, which would leak s1, and low bits too close to a rounding boundary; the hint checks guard the compression of t; (3) it holds a 32-byte seed and only the high 10 bits of each of 4 × 256 coefficients of t.

Source: [FIPS 204](https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.204.pdf).
