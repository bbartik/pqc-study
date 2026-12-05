# FN-DSA (FIPS 206 draft): compact lattice signatures

> **Status and scope.** FN-DSA is based on Falcon and is **not yet a final standard**. This chapter is conceptual: there is no lab, because the algorithm depends on floating-point Gaussian sampling that is easy to get wrong, and the standard text is not final. Treat sizes below as those of the Falcon specification and expect details to move.

## Status

NIST selected Falcon in 2022 and named the future standard FN-DSA (FIPS 206). In the latest NIST message I found, from 13 April 2026 on the NIST post-quantum forum, a NIST representative said the draft was "in the administrative approval chain" and that there was no concrete release date. It may have moved since. Check [NIST's post-quantum page](https://csrc.nist.gov/projects/post-quantum-cryptography) and the [FIPS 206 status thread](https://groups.google.com/a/list.nist.gov/g/pqc-forum/c/1HXzjlMUU6Y) before quoting a status in a requirement.

## A different construction from ML-DSA

| | ML-DSA | FN-DSA (Falcon) |
| --- | --- | --- |
| Pattern | Fiat-Shamir with aborts | Hash-and-sign (the GPV framework) |
| Lattice | Module lattices | NTRU lattices |
| Ring | Z_q[x]/(x²⁵⁶ + 1), q = 8,380,417 | Z_q[x]/(x^n + 1), n = 512 or 1,024, q = 12,289 |
| Signing | Mask, challenge, response, reject and retry | Hash the message to a point, then use a trapdoor to find a nearby short lattice vector |
| Randomness at signing | Mask y | Gaussian samples and a 40-byte salt |
| Hard to implement | Rejection loop side channels | Floating-point Gaussian sampler |

## The idea in four steps

1. **Key generation.** Pick small polynomials f and g, with f invertible mod q. The public key is h = g · f⁻¹ mod q. The secret is a short basis of the lattice defined by h: f, g and two more polynomials F, G with f·G − g·F = q. That short basis is the **trapdoor**. Computing it is the hard part of key generation.
2. **Hash.** Hash a random salt and the message to a ring element c.
3. **Sign.** Using the trapdoor, sample a short pair (s1, s2) with s1 + s2·h = c (mod q). The sampler is a fast Fourier "tree" sampler using floating-point Gaussians. Without the trapdoor, finding such a short pair is the SIS-type problem from the [SIS chapter](/sigs/01-sis.html), over NTRU lattices. Only s2 (compressed) and the salt are sent, because s1 can be recomputed.
4. **Verify.** Recompute c, then s1 = c − s2·h, and accept if the combined length of (s1, s2) is below a bound.

Why the sampler matters: a signature must not reveal the trapdoor. The lattice vector has to be drawn from a distribution that is independent of the secret basis. Doing that exactly is why the Gaussian sampler exists, and why it is delicate.

## Sizes (Falcon specification)

| Set | Category | Public key | Private key | Signature |
| --- | --- | --- | --- | --- |
| FN-DSA-512 | 1 | 897 B | 1,281 B | 666 B |
| FN-DSA-1024 | 5 | 1,793 B | 2,305 B | 1,280 B |

For comparison, ML-DSA-44 has a 1,312-byte public key and a 2,420-byte signature. The FN-DSA-512 signature is about a quarter of the size, and the public key about two thirds.

## Why it is hard to implement safely

- **Floating point.** The signer needs high-precision Gaussian sampling. Floating-point behavior varies by processor, and a mistake can bias the samples. Biased samples leak information about the secret basis.
- **Constant time.** Making the sampler run in constant time without special hardware or emulated floating point is difficult. NIST has said it is revisiting how signing is specified to make safe implementation easier.
- **Key generation** is also complex and slow compared with ML-DSA.
- Verification is simple: one polynomial multiplication and a norm check. That is why FN-DSA is attractive for verification-heavy settings.

## Where it fits

Verification-heavy and bandwidth-limited roles: certificate chains, constrained links and firmware verification, where small signatures count. For signing, most deployments should expect to keep the key in an HSM that has a vetted implementation, not to write their own. Do not write a requirement that cites FIPS 206 as final until it is.

## Check yourself

1. Which pattern does FN-DSA use, and how does it differ from ML-DSA's?
2. What is the trapdoor?
3. Why is FN-DSA's signature smaller than ML-DSA's?

Answers: (1) hash-and-sign, where a trapdoor produces a short vector near the hashed point, instead of mask-challenge-response with rejection; (2) the short basis f, g, F, G of the NTRU lattice; (3) NTRU lattices allow a much tighter short-vector distribution, and only one compressed polynomial is sent.
