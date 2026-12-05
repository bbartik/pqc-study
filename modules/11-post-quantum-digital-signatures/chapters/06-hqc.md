# HQC: a code-based backup KEM

> **Status and scope.** HQC was selected by NIST in March 2025 as a backup KEM. The standard, planned as FIPS 207, had not been published even as a draft in the latest source I found (an October 2026 IETF draft). This chapter is conceptual and has no lab. The tiny example uses a toy ring and says so.

## Why a backup

ML-KEM rests on module lattices. HQC (Hamming Quasi-Cyclic) rests on a different problem: decoding random quasi-cyclic codes in the Hamming metric. A break of module lattices would not break HQC, and the reverse. NIST's guidance is to keep migrating to ML-KEM now and treat HQC as insurance.

## The problem, in terms you already know

Compare with LWE:

| | LWE / ML-KEM | HQC |
| --- | --- | --- |
| Arithmetic | Integers mod q | Bits (mod 2) |
| Ring | Z_q[x]/(x²⁵⁶ + 1) | F₂[x]/(x^n − 1), with n a large prime |
| Noise | Small coefficients | **Few ones**: a polynomial with small Hamming weight |
| Cleaning up noise | Rounding to the nearest message point | An error-correcting code |
| Decryption failure | Noise too large | The code fails to decode |

Hamming weight is the number of ones. A "low-weight" polynomial is mostly zeros.

## A toy example

Work in F₂[x]/(x⁷ − 1) (n = 7, which is prime). Real HQC uses n above 17,000; this is for seeing the arithmetic only, and is not secure.

Take h = 1 + x + x³, secret y = 1 + x⁵ and secret x₀ = x + x⁴ (called x₀ to avoid confusion with the variable).

- h·y = (1 + x + x³)(1 + x⁵) = 1 + x + x³ + x⁵ + x⁶ + x⁸. Since x⁷ = 1, x⁸ = x, so the two x terms cancel (1 + 1 = 0 in F₂): h·y = 1 + x³ + x⁵ + x⁶, stored as [1, 0, 0, 1, 0, 1, 1].
- s = x₀ + h·y = 1 + x + x³ + x⁴ + x⁵ + x⁶, stored as [1, 1, 0, 1, 1, 1, 1].

The public key is (h, s). The secret key is (x₀, y). Recovering the secret from (h, s) means finding two sparse polynomials with x₀ + h·y = s, which is the quasi-cyclic syndrome decoding problem.

## The encryption outline

(The real standard also wraps this in a Fujisaki-Okamoto-style transform to get a KEM, much as ML-KEM does. See the [FO chapter](/kem/05-hashing-fo-implicit-rejection.html).)

1. **Key generation.** Choose a random h. Choose sparse secrets x₀ and y of Hamming weight w. Public key (h, s = x₀ + h·y).
2. **Encrypt message m.** Encode m with an error-correcting code to get a codeword. Choose sparse r₁, r₂ and e. Send u = r₁ + h·r₂ and v = codeword + s·r₂ + e.
3. **Decrypt.** Compute v − u·y. Over F₂, subtraction is addition, and the h·r₂·y terms cancel:

   v + u·y = codeword + (x₀·r₂ + r₁·y + e)

   The bracket is a product of sparse polynomials plus a sparse error, so it has relatively few ones. The code corrects them and recovers the codeword, and then m.

The decoder is a concatenation of a Reed-Solomon code and a duplicated Reed-Muller code. Its job is the same as the rounding step in the [LWE tutorial](/lwe/): clean up a small, bounded error. If the error is too large, decoding fails, so parameters keep that probability negligible.

## Sizes

These follow an October 2026 IETF draft for HQC in TLS 1.3. The draft states that its sizes need checking once FIPS 207 exists, and earlier versions of the HQC specification listed different sizes.

| Set | Category | Encapsulation key | Ciphertext | Shared secret |
| --- | --- | --- | --- | --- |
| HQC-1 (HQC-KEM-128) | 1 | 2,241 B | 4,433 B | 32 B |
| HQC-3 (HQC-KEM-192) | 3 | 4,514 B | 8,978 B | 32 B |
| HQC-5 (HQC-KEM-256) | 5 | 7,237 B | 14,421 B | 32 B |

For comparison, ML-KEM-768 has a 1,184-byte encapsulation key and a 1,088-byte ciphertext. HQC-1 is about twice the key size and four times the ciphertext, and slower.

## Planning

- Use ML-KEM first. HQC does not replace it.
- Make the KEM a negotiated parameter so adding HQC later is a configuration change. An IETF draft already defines HQC-based TLS 1.3 key exchange groups, but it waits on FIPS 207.
- Do not write a requirement that cites FIPS 207 as a final standard.

## Check yourself

1. What plays the role of "small noise" in HQC?
2. What replaces rounding in the decryption step?
3. Why is HQC useful if ML-KEM already exists?

Answers: (1) polynomials with few ones (low Hamming weight); (2) an error-correcting code decoder; (3) its security does not depend on lattices, so it protects against a lattice break.

Sources: [HQC-KEM for TLS 1.3 (IETF draft, October 2026)](https://www.ietf.org/archive/id/draft-preussmattsson-tls-hqckem-03.html); [HQC project](https://pqc-hqc.org/).
