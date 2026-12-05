# SHA-3, SHAKE, the Fujisaki-Okamoto transform and implicit rejection

*Related lab: [Lab 11](/labs/lab11-mlkem-internals.html). Lab 12 checks it against an independent implementation.*

## Two layers

ML-KEM is built in two layers.

1. **K-PKE**, a public-key encryption scheme that is the real counterpart of the toy LWE encryption. It is secure only against attackers who just watch (chosen-plaintext security).
2. **ML-KEM**, which wraps K-PKE with hashing so it also withstands attackers who submit chosen ciphertexts (chosen-ciphertext security). The wrapper is the **Fujisaki-Okamoto (FO) transform**.

## The hash functions (FIPS 203, section 4.1)

| Name | Built from | Used for |
| --- | --- | --- |
| H | SHA3-256 | hashing the encapsulation key |
| G | SHA3-512 | deriving two 32-byte values from one input: (ρ, σ) in key generation, and (K, r) in encapsulation |
| J | SHAKE256, 32-byte output | the implicit-rejection key |
| XOF | SHAKE128 | expanding the seed ρ into the matrix Â (`SampleNTT`) |
| PRF | SHAKE256 | expanding a seed into the bytes used to sample noise polynomials |

SHAKE128 and SHAKE256 are SHA-3 extendable-output functions: you absorb an input, then squeeze out as many bytes as you want.

## Key generation

ML-KEM.KeyGen (Algorithm 19) draws **two independent 32-byte random values, d and z**.

1. K-PKE.KeyGen(d): compute (ρ, σ) = G(d ‖ k), where k is a single byte. ρ expands into the public matrix Â; σ is the seed for the secret and error polynomials. Compute t̂ = Â∘ŝ + ê.
2. ek = ByteEncode₁₂(t̂) ‖ ρ.
3. dk = (ByteEncode₁₂(ŝ)) ‖ ek ‖ H(ek) ‖ z.

So the decapsulation key contains the K-PKE secret, a copy of the encapsulation key, its hash, and the extra random value z. z has no role in ordinary decryption. It exists only for implicit rejection.

## Encapsulation

ML-KEM.Encaps (Algorithm 20), run by the sender:

1. Draw a random 32-byte message m.
2. (K, r) = G(m ‖ H(ek)).
3. c = K-PKE.Encrypt(ek, m, r): the randomness r is not fresh, it is derived from m and the key.
4. Output the shared secret K (32 bytes) and the ciphertext c.

Hashing m with H(ek) ties the outputs to this particular key. Deriving r from m is the heart of FO: it lets the receiver re-run the encryption and check it.

## Decapsulation and implicit rejection

ML-KEM.Decaps (Algorithm 21), run by the receiver:

1. m′ = K-PKE.Decrypt(dk_pke, c).
2. (K′, r′) = G(m′ ‖ h), where h = H(ek) is stored in dk.
3. K̄ = J(z ‖ c).
4. c′ = K-PKE.Encrypt(ek, m′, r′): re-encrypt.
5. If c′ = c, the ciphertext is valid: output K′. **Otherwise output K̄**.

Step 5 is **implicit rejection**: a tampered ciphertext does not produce an error. It produces a different, pseudorandom 32-byte secret that depends on z, which the attacker never sees. The attacker learns nothing about whether the ciphertext was "almost valid", because the output looks random either way.

Consequence for protocols: the handshake does not fail at decapsulation. It fails later, when the two sides derive different keys and a Finished message or key-confirmation check does not verify. [Lab 11](/labs/lab11-mlkem-internals.html) prints this: a one-bit change gives a different 32-byte secret and no error.

FIPS 203 requires an implementation to destroy the internal rejection flag and never output it, and to destroy other intermediate values once they are no longer needed. The standard text I reviewed does not state a constant-time requirement. Constant-time execution is an implementation practice, and the guide's pitfalls chapter explains why you should insist on it from your library.

## The shared secret

The output K is **32 bytes for all three parameter sets**. Protocols never use it directly as a key. They feed it, together with other inputs, into a key derivation function: HKDF in TLS 1.3, the IKEv2 PRF, or a SHA-256 hash in SSH ([protocol pages](/protocols/)).

## Why FO is needed

K-PKE alone has a flaw that the toy scheme shares: an attacker who can submit modified ciphertexts and see whether decryption works can learn the secret key bit by bit. The FO transform removes that option, because any ciphertext not produced by honest encryption of some m with the derived r is rejected. And the rejection is implicit, so there is no oracle.

Next: [the notation map from the tutorial to FIPS 203](/kem/06-notation-map.html).
