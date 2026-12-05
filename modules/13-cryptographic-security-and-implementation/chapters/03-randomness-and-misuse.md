# Randomness, reuse and misuse

**Why this chapter.** Lattice schemes consume random bytes in several places, and what happens when randomness is wrong differs by scheme. Knowing which secret each random value protects tells you which bugs are fatal.

## Where the random bytes go

| Scheme | Random input | If it repeats or is predictable |
| --- | --- | --- |
| ML-KEM key generation | seeds d and z | an attacker who guesses d derives the key pair |
| ML-KEM encapsulation | message m (32 bytes) | same ek and m give the same ciphertext and shared key every time; a predictable m gives a predictable key |
| ML-DSA signing | per-signature randomness (hedged) or a fixed value (deterministic variant) | see below |

[Lab 25](/labs/lab25-acvp-known-answer-tests.html) shows the first two directly: the NIST vectors fix d, z and m, and the code reproduces the published output exactly. The point of a known-answer test is that the output is a pure function of its inputs. In a real run those inputs must come from a cryptographically secure generator.

## Deterministic versus hedged signing

FIPS 204 defines a default **hedged** signing mode that mixes fresh randomness into the signing computation, and a **deterministic** variant that uses a fixed value. Deterministic signing means the same message and key always yield the same signature, which makes testing easier and removes dependence on a good generator at signing time, at the cost of making some fault attacks easier. Hedging helps if the generator is weak or an attacker can inject faults. Check FIPS 204 for the exact options and their intended use.

Rejection sampling (module 11) is also a place where secret-dependent behaviour must not leak: the *number* of rejected attempts is public information by design and does not reveal the secret, because the final z is independent of s₁. The rejected intermediate values must never be released.

## Other classical failure modes the lesson carries over

- Reusing a per-signature nonce in a classical discrete-log signature scheme reveals the private key. The same lesson applies to lattice signatures: the masking vector y in Fiat-Shamir with aborts is secret, and two signatures made with the same y would let an attacker subtract them and learn information about s₁, because z = y + c·s₁. Treat every "random" input as security-critical.
- Mixing up domain separation (using one derived key for two purposes) can break protocols that are otherwise secure. Standards specify domain-separation bytes for a reason; do not remove them.

## Input validation as defence

Malformed keys and ciphertexts are an attack surface. FIPS 203 defines checks for encapsulation keys and decapsulation keys (module-13 lab 25 implements them). A decapsulation of a modified ciphertext must still return a key, not an error, so an attacker cannot use error messages as an oracle; that is implicit rejection (module 10).

## Educational, not standardized

Nothing here replaces reading the standards' sections on random-bit generation and on the exact signing modes.
