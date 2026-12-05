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

**You want to:** understand the mathematics, the algorithms, how they are implemented and how they are attacked.

| Step | Read or do | Time |
| --- | --- | --- |
| 1 | [Math foundations](/math/): modular arithmetic, vectors and matrices, linear systems, polynomial rings, lattices | 3 hours |
| 2 | Labs [1 to 3](/labs/): modular arithmetic, matrices, Gaussian elimination | 1 hour |
| 3 | [LWE, step by step](/lwe/) and the [playground](/lwe/playground/): change e and r, watch decryption fail | 2 hours |
| 4 | Labs [4 to 8](/labs/): LWE key generation, encryption, decryption, noise and failures, brute force | 2 hours |
| 5 | [From LWE to ML-KEM](/kem/): rings, modules, NTT, noise and compression, hashing, FO and implicit rejection, notation map | 3 hours |
| 6 | Labs [9 to 12](/labs/): polynomial arithmetic, Module-LWE, ML-KEM internals, comparison with an independent implementation | 4 hours |
| 7 | [Signatures](/sigs/): SIS, Fiat-Shamir with aborts, ML-DSA, SLH-DSA, FN-DSA, HQC and the whole map | 4 hours |
| 8 | Labs [13 to 15](/labs/): a toy SIS, a toy lattice signature with rejection sampling, hash-based signatures from scratch | 3 hours |
| 9 | Read FIPS [203](https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.203.pdf), [204](https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.204.pdf) and [205](https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.205.pdf) with the notation map open | 6 hours |
| 10 | [Guide 4 to 8 and 16](/guide/): lattices, ML-KEM, ML-DSA, hash-based signatures, pending algorithms, implementation pitfalls and attacks | 3 hours |
| 11 | [Quiz](/quiz/): the Math, LWE, ML-KEM internals and Signature math domains, then the rest | 1 hour |

**You should finish able to:** compute an LWE key pair, ciphertext and decryption by hand; explain why the noise must stay below q/4; describe each step of K-PKE and the FO wrapper; say why a library that matches a reference is still not a validated module; explain why ML-DSA rejects signing attempts; and name the hard problem under each of the five NIST algorithms.

## Notation you will meet

The tutorial uses **row vectors** (b = sA + e). FIPS 203 uses **column vectors** (t = As + e) and its own letters. The [notation map](/kem/06-notation-map.html) translates between them.

## Where to go next

- Network Architects who want depth: do steps 1 to 5 of the Cryptographic Engineering path, then the Notation map.
- Cryptographic Engineers who want deployment context: do the Network Architect steps 2 to 4.
- Glossary: [plain-language definitions](/glossary/).
