# Learning paths

Everything on this site fits one of two routes. Pick the one that matches your job. You can switch at any time, and the last step of each path points at the other one.

> The lab code, the LWE tutorial and the playground are **educational and insecure**. Never use them to protect real data. Use a maintained, validated library in production.

## Network Architect

**You want to:** deploy, interoperate and migrate. You need to know what changes on the wire, what breaks, which standards apply and when.

| Step | Read or do | Time |
| --- | --- | --- |
| 1 | [Guide 1 to 3](/guide/): status, the quantum threat, KEMs versus signatures | 45 min |
| 2 | [Protocol integration](/protocols/): TLS 1.3 and hybrid X25519MLKEM768, IKEv2, SSH, keys and forward secrecy, and the [RFC and standards map](/protocols/05-rfc-map.html) | 1.5 hours |
| 3 | [Guide 9 to 13](/guide/): hybrids, TLS, IPsec and SSH, PKI, network impact (MTU, middleboxes, fragmentation) | 2 hours |
| 4 | [Guide 14 and 15](/guide/): policy deadlines and the migration playbook | 1 hour |
| 5 | Labs: [hybrid TLS demo](/labs/) and [ML-KEM sizes](/labs/) (protocol demos at the bottom of the labs page) | 30 min |
| 6 | [Quiz](/quiz/): the Threat, Hybrid, TLS, IPsec, PKI, Network, Policy and Migration domains | 30 min |
| 7 | Optional: skim the [LWE tutorial](/lwe/) and the [signature map](/sigs/07-the-whole-map.html) to understand why sizes and failure modes are what they are | 1 hour |

**You should finish able to:** read a packet capture and tell a hybrid handshake from a classical one; explain why IKEv2 puts ML-KEM in IKE_INTERMEDIATE; build a crypto inventory; and write a migration plan with dates.

## Cryptographic Engineering

**You want to:** understand the mathematics, the algorithms, how they are implemented and how they are attacked. This path is the [thirteen-module curriculum](/modules/), in order. Each module's page has objectives, prerequisites, labs and completion criteria.

| Step | Module | Labs | Time |
| --- | --- | --- | --- |
| 1 | [Mathematical foundations](/modules/01-mathematical-foundations/): modular arithmetic, matrices, elimination, primes, inverses | [1 to 3, 26](/labs/) | 8 to 10 hours |
| 2 | [Classical cryptography](/modules/02-classical-cryptography/): Diffie-Hellman, RSA, elliptic curves, why Shor breaks them | [19 to 22](/labs/) | 6 to 8 hours |
| 3 | [Learning With Errors](/modules/03-learning-with-errors/), with the [playground](/lwe/playground/): change e and r, watch decryption fail; LPN and noise margins | [4 to 8, 27](/labs/) | 10 to 12 hours |
| 4 | [Computer representation and arithmetic](/modules/04-computer-representation-and-arithmetic/): overflow, NumPy dtypes, limbs, Barrett, packing | [16 to 18](/labs/) | 5 to 6 hours |
| 5 | [Lattice foundations](/modules/05-lattice-foundations/): good and bad bases, SVP and CVP | [28](/labs/) | 5 to 6 hours |
| 6 | [Polynomial arithmetic](/modules/06-polynomial-arithmetic/): the ring x^256 + 1 | [9](/labs/) | 5 to 6 hours |
| 7 | [Ring-LWE](/modules/07-ring-lwe/) | [29](/labs/) | 4 to 5 hours |
| 8 | [Module-LWE](/modules/08-module-lwe/) | [10](/labs/) | 3 hours |
| 9 | [Number Theoretic Transform](/modules/09-number-theoretic-transform/) | [30](/labs/) | 5 to 6 hours |
| 10 | [ML-KEM](/modules/10-ml-kem/): parameters, compression, FO transform, implicit rejection, notation map | [11, 12](/labs/) | 8 to 10 hours |
| 11 | [Post-quantum signatures](/modules/11-post-quantum-digital-signatures/): SIS, ML-DSA, SLH-DSA, FN-DSA, HQC | [13 to 15](/labs/) | 10 to 12 hours |
| 12 | [Protocol integration](/modules/12-pqc-protocol-integration/): TLS 1.3, IKEv2, SSH, the RFC map | [demos](/labs/) | 6 to 8 hours |
| 13 | [Security and implementation](/modules/13-cryptographic-security-and-implementation/): lattice reduction, side channels, NIST test vectors | [23 to 25](/labs/) | 8 to 10 hours |
| 14 | Read FIPS [203](https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.203.pdf), [204](https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.204.pdf) and [205](https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.205.pdf) with the notation map open | | 6 hours |
| 15 | [Guide 4 to 8 and 16](/guide/): lattices, ML-KEM, ML-DSA, hash-based signatures, pending algorithms, implementation pitfalls | | 3 hours |
| 16 | [Quiz](/quiz/): the Classical, Computer arithmetic, Math, LWE, ML-KEM internals, Signature math and Attacks domains, then the rest | | 1.5 hours |

Short on time: modules 1, 3, 6, 8, 10 and 13 are the shortest route from nothing to ML-KEM and how it fails.

**You should finish able to:** compute an LWE key pair, ciphertext and decryption by hand; explain why the noise must stay below q/4; choose a safe integer width from a bound; describe each step of K-PKE and the FO wrapper; say why a library that passes NIST test vectors is still not a validated module; explain why ML-DSA rejects signing attempts; and name the hard problem under each of the five NIST algorithms.

## Notation you will meet

The tutorial uses **row vectors** (b = sA + e). FIPS 203 uses **column vectors** (t = As + e) and its own letters. The [notation map](/kem/06-notation-map.html) translates between them.

## Where to go next

- Network Architects who want depth: do steps 1 to 5 of the Cryptographic Engineering path, then the Notation map.
- Cryptographic Engineers who want deployment context: do the Network Architect steps 2 to 4.
- Glossary: [plain-language definitions](/glossary/).
