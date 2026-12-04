# Learning paths

Everything on this site fits one of two routes. Pick the one that matches your job. You can switch at any time, and the last step of each path points at the other one.

> The lab code, the LWE tutorial and the playground are **educational and insecure**. Never use them to protect real data. Use a maintained, validated library in production.

## Network Architect

**You want to:** deploy, interoperate and migrate. You need to know what changes on the wire, what breaks, which standards apply and when.

| Step | Read or do | Time |
| --- | --- | --- |
| 1 | [Guide 1 to 3](/guide/): status, the quantum threat, KEMs versus signatures | 45 min |
| 2 | [Protocol integration](/protocols/): TLS 1.3 and hybrid X25519MLKEM768, IKEv2, SSH, keys and forward secrecy | 1 hour |
| 3 | [Guide 9 to 13](/guide/): hybrids, TLS, IPsec and SSH, PKI, network impact (MTU, middleboxes, fragmentation) | 2 hours |
| 4 | [Guide 14 and 15](/guide/): policy deadlines and the migration playbook | 1 hour |
| 5 | Labs: [hybrid TLS demo](/labs/) and [ML-KEM sizes](/labs/) (protocol demos at the bottom of the labs page) | 30 min |
| 6 | [Quiz](/quiz/): the Threat, Hybrid, TLS, IPsec, PKI, Network, Policy and Migration domains | 30 min |
| 7 | Optional: skim the [LWE tutorial](/lwe/) to understand why sizes and failure modes are what they are | 1 hour |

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
| 7 | Read FIPS [203](https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.203.pdf) and [204](https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.204.pdf) with the notation map open | 4 hours |
| 8 | [Guide 4 to 8 and 16](/guide/): lattices, ML-KEM, ML-DSA, hash-based signatures, pending algorithms, implementation pitfalls and attacks | 3 hours |
| 9 | [Quiz](/quiz/): the Math, LWE and ML-KEM internals domains, then the rest | 1 hour |

**You should finish able to:** compute an LWE key pair, ciphertext and decryption by hand; explain why the noise must stay below q/4; describe each step of K-PKE and the FO wrapper; and say why a library that matches a reference is still not a validated module.

## Notation you will meet

The tutorial uses **row vectors** (b = sA + e). FIPS 203 uses **column vectors** (t = As + e) and its own letters. The [notation map](/kem/06-notation-map.html) translates between them.

## Where to go next

- Network Architects who want depth: do steps 1 to 5 of the Cryptographic Engineering path, then the Notation map.
- Cryptographic Engineers who want deployment context: do the Network Architect steps 2 to 4.
- Glossary: [plain-language definitions](/glossary/).
