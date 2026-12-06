# The Ultimate Post-Quantum Cryptography Study Guide

As of 3 December 2026

## 1. Read this first: scope and status (December 2026)

Post-quantum cryptography (PQC) is now a deployment problem, not a research problem: three NIST standards are final, major stacks ship hybrid key exchange by default, and US federal deadlines begin in 2030.

New terms are defined in the glossary on the site (/glossary/) and in section 18. This guide is written for a network engineer or architect. It explains what each algorithm does, how it lands in TLS, IPsec, SSH and PKI, what it costs on the wire, and how to plan a migration. The math is covered only to the depth needed to reason about security properties and sizes, not to implement the algorithms.

**Reading paths**

- Sections 2 to 4: why PQC exists and the math in plain language.
- Sections 5 to 8: the algorithms (ML-KEM, ML-DSA, SLH-DSA, FN-DSA, HQC).
- Sections 9 to 13: hybrids, protocols, PKI and the network impact.
- Sections 14 to 16: policy, migration planning and implementation pitfalls.
- Sections 17 and 18: labs, cheat sheets, glossary and sources. The companion quiz follows the same section order.
- Mathematics: the site also has a math foundations course, a step-by-step Learning With Errors tutorial with an interactive playground, chapters that bridge the toy scheme to FIPS 203, a signatures book (SIS, Fiat-Shamir with aborts, ML-DSA, SLH-DSA, FN-DSA, HQC), protocol sequence diagrams and fifteen progressive labs. Two learning paths (Network Architect and Cryptographic Engineering) tell you what to read in which order.

**Status snapshot, 3 December 2026**

Standards status moves quickly. Treat this table as a dated snapshot and re-check the primary source before you rely on a row.

| Item | Status | What to know |
| --- | --- | --- |
| FIPS 203 (ML-KEM) | Final, August 2024 | The primary NIST key encapsulation standard. A KEM is a way for two sides to agree on a shared secret using public keys (section 3 and the glossary). |
| FIPS 204 (ML-DSA) | Final, August 2024 | The primary general-purpose signature standard. |
| FIPS 205 (SLH-DSA) | Final, August 2024 | Hash-based backup signature. |
| FIPS 206 (FN-DSA) | Still draft in the sources checked | Falcon-based, compact signatures. Final was expected late 2026 or early 2027. |
| FIPS 207 (HQC-KEM) | Not yet published as a draft, per an October 2026 IETF draft | Code-based backup KEM. Final targeted for 2027. |
| NIST IR 8547 | Final, 27 October 2026 | Quantum-vulnerable public-key crypto deprecated after 2030, disallowed after 2035. |
| Hybrid TLS 1.3 groups | RFC 10024 (August 2026, Standards Track), and deployed | X25519MLKEM768 (0x11EC) is the common default and the only group IANA marks Recommended. Framework: RFC 9954 (July 2026, Informational). |
| Pure ML-KEM in TLS 1.3 | IETF draft (-11, September 2026), intended Informational | Groups 0x0200 to 0x0202, all marked not Recommended. |
| ML-DSA in X.509 | RFC 9881, October 2025 | Certificate and CRL algorithm identifiers. |
| ML-DSA in TLS 1.3 | IETF draft (-06, September 2026), in the RFC Editor queue | SignatureScheme values 0x0904 to 0x0906. |
| ML-KEM in IKEv2 | IETF draft (-09, July 2026) | Builds on RFC 9370 multiple key exchanges. |
| OpenSSH | Hybrid default since 10.0 (April 2025) | mlkem768x25519-sha256, specified in RFC 10042 (August 2026, Informational). |
| OpenSSL | 3.5 added ML-KEM, ML-DSA, SLH-DSA | Hybrid groups preferred by default. |
| Web traffic | About 52% of human traffic on Cloudflare used PQ key exchange in 2025 | Mostly browser-driven. |

**Three labels used throughout**

- **Final**: a published standard you can cite in a requirement. An RFC is not automatically a standard: Informational RFCs are guidance. The [RFC and standards map](/protocols/05-rfc-map.html) lists the status of each one.
- **Draft**: a working document that can still change code points or details.
- **Deployed**: shipping in products, which is not the same as standardized.

## 2. The quantum threat

A cryptographically relevant quantum computer (CRQC) would break RSA, finite-field Diffie-Hellman, ECDH, ECDSA and EdDSA outright, but only weaken AES and SHA by a square-root factor. The migration is therefore about public-key cryptography, not symmetric cryptography or hashing.

**Which algorithms are affected**

| Primitive | Quantum attack | Effect | Response |
| --- | --- | --- | --- |
| RSA | Shor (factoring) | Polynomial time, fully broken | Replace |
| Finite-field DH, DSA | Shor (discrete log) | Fully broken | Replace |
| ECDH, ECDSA, EdDSA, X25519 | Shor (elliptic-curve discrete log) | Fully broken | Replace |
| AES | Grover (search) | Quadratic speedup, so AES-256 behaves like a 128-bit cipher | Keep, prefer AES-256 for long-lived data |
| SHA-2, SHA-3, HMAC, HKDF | Grover and collision variants | Small margin loss | Keep, SHA-384 or larger where policy requires |

NIST considers approved symmetric algorithms significantly less vulnerable and does not expect to replace them as part of this transition. Grover's algorithm also parallelizes poorly, so the real-world cost is higher than the headline speedup suggests.

**Harvest now, decrypt later (HNDL)**

An adversary can record encrypted traffic today and decrypt it once a CRQC exists. This makes key exchange urgent today, because the recorded session keys are protected only by the key exchange. Authentication is different: forging a live handshake needs a CRQC at the moment of the attack. The exceptions are long-lived signatures, such as firmware roots of trust, code signing and archived documents, where a forged signature could be accepted years later.

The timeline below shows why the key exchange is the urgent part.

```seq
participants: Sender | Attacker | Receiver
---- Today: classical key exchange (ECDH, RSA)
Sender -> Receiver: Handshake and encrypted data
Attacker: Records everything on the wire, including the key exchange. Cannot read it yet.
---- Years later: a CRQC exists
Attacker: Runs Shor's algorithm on the recorded key exchange, recovers the session key, decrypts the old traffic
---- With a KEM key exchange (ML-KEM, hybrid)
Attacker: The recording is the same, but there is no discrete-log or factoring problem for Shor to solve. The old traffic stays unreadable.
```

**Mosca's inequality**

Let X be how long the data must stay confidential, Y the time your migration will take, and Z the time until a CRQC exists. You have a problem whenever:

```latex
X + Y > Z
```

Nobody knows Z, so the practical lever is to shrink Y by starting now and to prioritize the data with the largest X. NIST IR 8547 anchors its urgency on this reasoning.

**How expensive is the attack? Estimates keep falling**

| Year | Estimate to factor RSA-2048 | Source type |
| --- | --- | --- |
| 2012 | About 1 billion physical qubits | Published estimate |
| 2019 | About 20 million physical qubits, about 8 hours | Gidney and Ekera |
| May 2025 | Under 1 million physical qubits, under a week | Gidney, Google Quantum AI |
| February 2026 | Under 100,000 physical qubits claimed, using quantum LDPC codes | Preprint claim, not yet broadly validated |

These are resource estimates under stated assumptions (surface-code error rates, cycle times, connectivity), not hardware. Google's 2025 post noted that today's machines with usable error rates have on the order of 100 to 1,000 qubits. Expert timelines for a CRQC are uncertain; the OpenSSH project cites a range of 5 to 20 years, with many observers expecting the mid-2030s.

**Where this shows up on a network**

- TLS, SSH and IKEv2 key exchange: harvestable today, migrate first.
- Certificates, SSH host keys, code signing, firmware signing: forgery risk, migrate on the longest-lived trust anchors first.
- Pre-shared-key designs are already quantum-resistant if the key has enough entropy. IKEv2 post-quantum preshared keys (RFC 8784) were defined as a stopgap for this reason.

## 3. Foundations: KEMs, signatures and security categories

PQC replaces two public-key jobs, key establishment and digital signatures, with new primitives drawn from several math families. The biggest conceptual change for a network engineer is that key establishment becomes a KEM, not a Diffie-Hellman exchange.

**KEM versus Diffie-Hellman**

In Diffie-Hellman both sides generate a keypair and each combines its private key with the other's public key. A KEM has asymmetric roles. The receiver publishes an encapsulation key (ek). The sender runs Encaps(ek) to get a ciphertext (ct) and a shared secret (ss). The receiver runs Decaps(dk, ct) to recover the same ss.

| Step | ECDH (X25519) | KEM (ML-KEM-768) |
| --- | --- | --- |
| Client sends | Ephemeral public key, 32 bytes | Encapsulation key, 1,184 bytes |
| Server sends | Ephemeral public key, 32 bytes | Ciphertext, 1,088 bytes |
| Client derives secret | ECDH(client private, server public) | Decaps(dk, ct) |
| Server derives secret | ECDH(server private, client public) | Output of Encaps(ek) |
| Shared secret size | 32 bytes | 32 bytes |

The same two exchanges as message flows. Both end with the same 32-byte secret on each side, but the KEM roles are not symmetric: the server never has a key pair of its own.

**ECDH (X25519)**

```seq
participants: Client | Server
Client, Server: Both sides generate a key pair
Client -> Server: Client public key (32 B)
Server -> Client: Server public key (32 B)
Client, Server: Each side runs the ECDH calculation and gets the same 32-byte secret
```

**ML-KEM-768**

```seq
participants: Client | Server
Client: KeyGen gives ek and dk. Keep dk secret.
Client -> Server: Encapsulation key ek (1,184 B)
Server: Encaps(ek) produces the 32-byte secret K and the ciphertext ct
Server -> Client: Ciphertext ct (1,088 B)
Client: Decaps(dk, ct) recovers the same 32-byte secret K
```

Three consequences follow from the KEM shape:

- **Forward secrecy still needs ephemeral keys.** The client must generate a fresh ek per handshake. Reusing an ek reintroduces the static-key problem you already know from static RSA and static DH.
- **Authentication is separate.** A KEM gives you a shared secret, not proof of identity. TLS still authenticates with signatures over the transcript.
- **The client moves first and carries the big object.** In TLS the client's key share holds the ek, so the ClientHello grows by about 1.2 KB.

**NIST security categories**

NIST defines security categories by comparison to brute-force attacks on well-known primitives. Categories 1, 3 and 5 match key search on AES-128, AES-192 and AES-256. Categories 2 and 4 match collision search on SHA-256 and SHA-384.

| Category | Reference | ML-KEM | ML-DSA | SLH-DSA | FN-DSA |
| --- | --- | --- | --- | --- | --- |
| 1 | AES-128 key search | ML-KEM-512 | none | 128s, 128f | FN-DSA-512 |
| 2 | SHA-256 collision | none | ML-DSA-44 | none | none |
| 3 | AES-192 key search | ML-KEM-768 | ML-DSA-65 | 192s, 192f | none |
| 5 | AES-256 key search | ML-KEM-1024 | ML-DSA-87 | 256s, 256f | FN-DSA-1024 |

NIST IR 8547 recommends ML-KEM-768 as the default key-establishment parameter set. The NSA's CNSA 2.0 requires the category 5 sets for national security systems.

**The math families**

| Family | Hard problem | Standardized schemes | Trade-off |
| --- | --- | --- | --- |
| Module lattices | Module-LWE, Module-SIS | ML-KEM, ML-DSA | Fast and compact enough; younger than classical assumptions |
| NTRU lattices | NTRU and SIS over NTRU lattices | FN-DSA (Falcon), draft | Smallest lattice signatures; hard-to-implement floating-point sampling |
| Hash-based | Preimage and second-preimage resistance of hash functions | SLH-DSA, LMS, XMSS | Most conservative assumption; large signatures or state to manage |
| Code-based | Decoding random quasi-cyclic codes | HQC (selected, FIPS 207 pending) | Different math from lattices; larger keys and ciphertexts |

Isogeny and multivariate schemes had candidates too, but two of them (SIKE and Rainbow) were broken on ordinary computers in 2022 during the NIST process. That history is the reason for hybrids and for keeping a non-lattice backup in the portfolio.

## 4. Lattices without the PhD

ML-KEM and ML-DSA both hide a secret inside noisy linear algebra, and recovering the secret from the noise is believed hard for classical and quantum computers alike. You do not need the proofs, but you need the intuition, because it explains the sizes, the speed and the failure modes you will meet later.

**Learning With Errors (LWE) in one paragraph**

Pick a secret vector s. Publish many equations of the form b = A·s + e, where A is a public random matrix and e is a small random error vector. Without e, ordinary Gaussian elimination recovers s instantly. With e, the system becomes a noisy decoding problem over a high-dimensional lattice, and no efficient classical or quantum algorithm is known.

```latex
b = A s + e \pmod q
```

**Why "module" lattices**

Plain LWE needs large matrices, so keys are huge. Ring-LWE shrinks them by using polynomials, but adds algebraic structure. Module-LWE sits in between: matrices of small polynomials. That is where ML-KEM and ML-DSA live. The polynomial size is fixed at 256 coefficients and the modulus is fixed per algorithm. The security levels differ in the module rank (the matrix dimension) and also in the noise and compression settings: ML-KEM varies the noise parameters η1 and η2 and the compression bits du and dv, and ML-DSA varies η, τ, γ1, γ2, β and ω. Section 5 and section 6 give the full tables.

| Property | ML-KEM | ML-DSA |
| --- | --- | --- |
| Polynomial ring | Z_q[x]/(x^256 + 1), degree at most 255 | Z_q[x]/(x^256 + 1), degree at most 255 |
| Modulus q | 3,329 | 8,380,417 |
| Module dimension | k = 2, 3 or 4 | (k, l) = (4,4), (6,5) or (8,7) |
| What changes with the level | k, noise (η1, η2) and compression (du, dv); key and ciphertext size follow | (k, l), η, τ, γ1, γ2, ω; key and signature size follow |

**Why it is fast**

Polynomial multiplication uses the Number Theoretic Transform (NTT), the finite-field cousin of the FFT. This is why ML-KEM key generation and encapsulation take tens of microseconds on a modern CPU and are in the same range as X25519, or faster, even though the objects on the wire are much bigger.

**Why the sizes are what they are**

The ciphertext must carry enough information to allow decoding despite the noise, and the public key carries the matrix seed plus the noisy vector. Compression drops low-order bits of the coefficients to save bytes. That rounding adds to the noise already in the ciphertext, and decryption works only while the accumulated noise stays below a threshold. FIPS 203 (Table 1) gives the resulting decapsulation failure probability, which accounts for both the sampled noise and the compression error, as 2^-138.8 for ML-KEM-512, 2^-164.8 for ML-KEM-768 and 2^-174.8 for ML-KEM-1024. You will never see one in practice.

**Why signatures are different from encryption**

ML-DSA uses the Fiat-Shamir with aborts technique. The signer picks a random masking vector, computes a commitment and a challenge, and responds with a vector that must be small. If the response would leak information about the secret key, the signer discards it and retries (a rejection). Two consequences matter operationally:

- Signing time varies per message. FIPS 204 lists the expected number of signing-loop repetitions as 4.25 for ML-DSA-44, 5.1 for ML-DSA-65 and 3.85 for ML-DSA-87. Verification uses only public data, so it is deterministic and fast.
- Randomness quality matters for signing. FIPS 204 defaults to a hedged mode that mixes fresh randomness with the key and message, so a weak RNG degrades to deterministic signing instead of failing catastrophically.

**What is and is not proven**

Reductions exist from LWE-type problems to worst-case lattice problems, and the FO transform has security proofs, but the NIST parameter sets are not chosen from those reductions. They are chosen from the estimated cost of the best known attacks, which are lattice reduction algorithms such as BKZ with sieving, with a safety margin. Treat the security of ML-KEM and ML-DSA as a well-studied assumption, not as a proof that the standardized parameters are unbreakable. The caveat to remember is that lattice cryptanalysis is younger than integer factoring. April 2024 saw a claimed quantum algorithm for certain lattice problems that was withdrawn after a flaw was found, and it shows why the field keeps hybrids and non-lattice backups (HQC, SLH-DSA) in the portfolio.

## 5. ML-KEM (FIPS 203) in depth

ML-KEM is the standardized form of CRYSTALS-Kyber and the only post-quantum key establishment algorithm in a final NIST standard today. It is a KEM with three algorithms, each with a fixed-size output.

**The three algorithms**

1. **KeyGen()** returns an encapsulation key ek (public) and a decapsulation key dk (private).
2. **Encaps(ek)** returns a 32-byte shared secret ss and a ciphertext ct.
3. **Decaps(dk, ct)** returns the same 32-byte ss.

**What happens inside Encaps and Decaps**

ML-KEM wraps a simple public-key encryption scheme (K-PKE) in the Fujisaki-Okamoto transform. The wrapping is what makes tampering detectable.

```seq
participants: Sender | Receiver
Receiver: KeyGen: draw d and z. ek = public key of the inner scheme, dk holds the inner private key, ek, a hash of ek, and z.
Receiver -> Sender: ek
Sender: Draw random m. Hash m with the hash of ek to get the shared secret K and the coins r.
Sender: Encrypt m under ek using coins r. This is the ciphertext ct.
Sender -> Receiver: ct
Receiver: Decrypt ct with the inner private key to get m'. Recompute K' and r' from m'.
Receiver: Re-encrypt m' under ek with r' to get ct'. Compare ct' with ct.
---- ct' equals ct: output K'.  ct' differs: output a pseudorandom value from z and ct (implicit rejection)
```

**Algorithm parameters**

All three sets use n = 256 and q = 3,329. The ring is R_q = Z_q[x]/(x^256 + 1), so every polynomial has degree at most 255. The sets differ in more than the module rank k.

| Set | k | η1 | η2 | du | dv | Failure probability (FIPS 203 Table 1) |
| --- | --- | --- | --- | --- | --- | --- |
| ML-KEM-512 | 2 | 3 | 2 | 10 | 4 | 2^-138.8 |
| ML-KEM-768 | 3 | 2 | 2 | 10 | 4 | 2^-164.8 |
| ML-KEM-1024 | 4 | 2 | 2 | 11 | 5 | 2^-174.8 |

η1 and η2 set the width of the noise used in key generation and encryption. du and dv set how many bits each ciphertext coefficient keeps after compression. Sizes follow from these: ek is 384k + 32 bytes, dk is 768k + 96 bytes and the ciphertext is 32(du·k + dv) bytes.

**Parameter sets and sizes (bytes)**

| Set | NIST category | ek (public) | dk (private) | Ciphertext | Shared secret |
| --- | --- | --- | --- | --- | --- |
| ML-KEM-512 | 1 | 800 | 1,632 | 768 | 32 |
| ML-KEM-768 | 3 | 1,184 | 2,400 | 1,088 | 32 |
| ML-KEM-1024 | 5 | 1,568 | 3,168 | 1,568 | 32 |

For scale, an X25519 public key is 32 bytes. These sizes drive the network effects in section 13.

**Design points worth knowing**

- **CCA security through the Fujisaki-Okamoto (FO) transform.** The core scheme is only secure against passive attackers. FO re-encrypts during decapsulation and compares, which makes chosen-ciphertext attacks fail. This is why ML-KEM keys may be reused safely in principle, but you should still use ephemeral keys for forward secrecy in protocols.
- **Implicit rejection.** If a ciphertext is invalid or tampered with, Decaps does not return an error. It returns a pseudorandom secret derived from the ciphertext and a secret value. The handshake then fails later, at the Finished message or the key confirmation step. This denies an attacker a clean oracle. The IKEv2 draft calls this out explicitly.
- **No authentication.** An ML-KEM exchange tells you nothing about who is on the other end. Combine it with signatures or a PSK.
- **Randomness inputs.** ML-KEM.KeyGen draws two independent 32-byte random values, d and z (FIPS 203, Algorithm 19). d is expanded into the matrix seed ρ and the noise seed σ, and z is kept in the decapsulation key for implicit rejection. ML-KEM.Encaps draws one 32-byte value m. A bad RNG breaks security, so use the platform CSPRNG and a validated module. FIPS 203 does not state a constant-time requirement in the standard text; constant-time execution is an implementation practice you should require from your library vendor (section 16).

**Mandatory input checks (FIPS 203, section 7)**

| Check | Who performs it | What it does |
| --- | --- | --- |
| Encapsulation key check (7.2) | Sender, before Encaps | Verifies length and that coefficients are reduced mod q |
| Ciphertext type check (7.3) | Receiver, before Decaps | Verifies the length matches the parameter set |
| Decapsulation key check (7.3) | Receiver, when loading a stored key | Verifies the key hash and structure |

RFC 10024 requires the server to run the encapsulation key check on the client's key share and abort with an illegal\_parameter alert on failure. IKEv2 requires responders to do the same.

**Where the 32-byte secret goes**

Protocols do not use ss directly as an encryption key. TLS 1.3 feeds it into HKDF as the (EC)DHE input to the handshake secret. IKEv2 mixes it into SK\_d, SK\_a and SK\_e. Use the KDF your protocol specifies and never truncate or reuse ss across contexts.

**Which parameter set should you choose?**

| Situation | Choice | Reason |
| --- | --- | --- |
| General enterprise and internet TLS | ML-KEM-768 | NIST IR 8547 default; what browsers deploy |
| National security systems | ML-KEM-1024 | Required by CNSA 2.0 |
| Constrained devices where 768 does not fit | ML-KEM-512 | Smallest size; still category 1; lowest margin |
| IKEv2 over UDP with unknown path MTU | Hybrid with an additional key exchange after IKE\_SA\_INIT, or 512 in IKE\_SA\_INIT | 768 and 1024 payloads can exceed typical MTUs |

## 6. ML-DSA (FIPS 204) in depth

ML-DSA, formerly CRYSTALS-Dilithium, is NIST's primary general-purpose signature. It is fast and has no state to manage, and its cost is size: signatures and public keys are 40 to 70 times larger than ECDSA P-256.

**How signing and verifying fit together**

```seq
participants: Signer | Verifier
Signer: Hold the secret key. Hash the message with the public key into mu.
Signer: Loop: draw a random masking vector y, compute w = Ay, derive a challenge c from mu and the high bits of w, compute z = y + c times the secret.
Signer: Rejection check: if z or the low bits could leak the secret, throw this attempt away and draw a new y.
Signer -> Verifier: Message and signature (c-tilde, z, hint h)
Verifier: Check that z is small enough. Recompute w from A, z, c and the public key, use the hint h to fix the rounding.
Verifier: Re-derive the challenge from mu and the recomputed w. Accept only if it equals c-tilde.
```

**Parameter sets and sizes (bytes)**

| Set | NIST category | Public key | Private key | Signature |
| --- | --- | --- | --- | --- |
| ML-DSA-44 | 2 | 1,312 | 2,560 | 2,420 |
| ML-DSA-65 | 3 | 1,952 | 4,032 | 3,309 |
| ML-DSA-87 | 5 | 2,592 | 4,896 | 4,627 |
| Ed25519 (reference) | about 1 | 32 | 32 | 64 |
| ECDSA P-256 (reference) | about 1 | 64 | 32 | about 64 |

**Operational properties**

- **Stateless.** Unlike LMS and XMSS, you can sign from many servers with one key and restore from backup without risk.
- **Hedged signing by default.** FIPS 204 mixes fresh randomness into each signature, with a deterministic variant allowed. Hedged mode protects against fault injection and weak RNG state better than pure determinism.
- **Context strings.** A signature can be bound to a context string of up to 255 bytes. The ML-DSA certificate profile (RFC 9881) uses an empty context. Protocols that sign in multiple roles should use distinct contexts to prevent cross-protocol reuse.
- **Pure and pre-hash modes.** Pure ML-DSA signs the message directly. HashML-DSA signs a digest. RFC 9881 specifies only the pure form for X.509. Large-message and HSM workflows use ExternalMu-ML-DSA, which the RFC covers in an appendix.
- **Private key formats.** RFC 9881 describes seed-only, expanded and combined private key encodings. A 32-byte seed is the smallest portable form, and the expanded form is what some hardware stores.

**Where ML-DSA appears in the network stack**

| Use | Status | Notes |
| --- | --- | --- |
| X.509 certificates and CRLs | RFC 9881 (October 2025) | OIDs under 2.16.840.1.101.3.4.3 |
| TLS 1.3 authentication | IETF draft draft-ietf-tls-mldsa | mldsa44 = 0x0904, mldsa65 = 0x0905, mldsa87 = 0x0906 |
| CNSA 2.0 general signatures | Required | ML-DSA-87 only |
| WebPKI public certificates | Not planned for classic X.509 | Chrome is pursuing Merkle Tree Certificates instead (section 12) |

**Which set should you pick?**

An OpenSSL list post in March 2026 reported that engineers at large web operators consider ML-DSA-44 an adequate margin for TLS, and it is the smallest set. Treat that as one practitioner view, not policy. National security systems must use ML-DSA-87. Enterprise private PKI usually lands on ML-DSA-65 as the balanced choice. Choose by the lifetime of the thing being signed: a short-lived leaf certificate tolerates 44, while a root CA that must remain trusted for 20 years deserves 65 or 87.

**Gotchas**

- A chain of three ML-DSA-65 certificates carries roughly 3 × (1,952 + 3,309) bytes of keys and signatures, about 15.8 KB before names and extensions. That is the main reason the web is exploring alternatives to X.509 chains.
- Rejection sampling makes signing time variable. Benchmark signing on your HSM or cloud KMS before committing to a signing rate.

## 7. Hash-based signatures: SLH-DSA, LMS and XMSS

Hash-based signatures rest only on the security of a hash function, which makes them the most conservative option available. They pay for it in signature size, signing speed or state management, so they fit niches: root keys, firmware and code signing, and as a hedge against a lattice break.

**How an SLH-DSA signature is checked**

```seq
participants: Signer | Verifier
Signer: Public key is the root of a tree of trees. Pick a leaf from the message hash, sign the message digest with a one-time hash-chain key (WOTS+) at that leaf.
Signer -> Verifier: Message, the leaf choice, the one-time signature, and the sibling hashes up each tree (the authentication path)
Verifier: Rebuild the one-time public key from the signature by finishing each hash chain.
Verifier: Hash upward with the sibling hashes, layer by layer, to a candidate root.
Verifier: Accept if the candidate root equals the public key.
```

**Two families**

| Family | Standard | State | Typical role |
| --- | --- | --- | --- |
| SLH-DSA (SPHINCS+) | FIPS 205 | Stateless | General-purpose backup signature |
| LMS and HSS | NIST SP 800-208, RFC 8554 | Stateful | Firmware and software signing |
| XMSS and XMSS-MT | NIST SP 800-208, RFC 8391 | Stateful | Firmware and software signing |

**SLH-DSA parameter sets (bytes)**

Each level comes in an s (small signature, slow signing) and f (fast signing, large signature) variant. Public keys are tiny; signatures are not.

| Set | Category | Public key | Signature |
| --- | --- | --- | --- |
| SLH-DSA-128s | 1 | 32 | 7,856 |
| SLH-DSA-128f | 1 | 32 | 17,088 |
| SLH-DSA-192s | 3 | 48 | 16,224 |
| SLH-DSA-192f | 3 | 48 | 35,664 |
| SLH-DSA-256s | 5 | 64 | 29,792 |
| SLH-DSA-256f | 5 | 64 | 49,856 |

Each level is available with SHA-2 or SHAKE as the underlying hash, so FIPS 205 defines twelve sets in total.

**The state problem in LMS and XMSS**

A stateful scheme signs with one-time keys from a tree. Each leaf must be used exactly once. Signing twice with the same leaf leaks enough to forge signatures. State is therefore the risk:

- Restoring a VM snapshot or backup rewinds the counter.
- Cloning an HSM or running two signers with the same key reuses leaves.
- A crash between signing and persisting the counter can reuse a leaf.

NIST SP 800-208 requires the state to be handled inside a validated hardware module. This is why stateful schemes suit a controlled signing ceremony and not a general-purpose service.

**Where they appear**

- CNSA 2.0 designates LMS and XMSS for software and firmware signing, with exclusive use targeted by 2030 for that category.
- Secure boot and firmware verification are the prime use cases because the verifier is tiny, fixed in hardware and impossible to upgrade later.
- SLH-DSA is rarely proposed for TLS because of the 8 to 50 KB signatures. Its value is as a different-math fallback if lattice signatures are ever weakened.

**Choosing among them**

| Need | Choice |
| --- | --- |
| Firmware root of trust, controlled signing | LMS or XMSS in an HSM |
| Long-lived root where you cannot manage state | SLH-DSA |
| Interactive protocols (TLS, IKE, SSH) | ML-DSA (or FN-DSA once final) |

## 8. Pending and backup algorithms: FN-DSA and HQC

Two more NIST algorithms are selected but not final: FN-DSA (a compact signature) and HQC (a backup KEM). Plan for them, but do not put either into a requirement that has to cite a final standard.

**FN-DSA (FIPS 206, based on Falcon)**

- **Status:** NIST submitted the draft for approval on 28 August 2025. The sources checked for this guide describe the initial public draft as awaiting release, with a final standard expected in late 2026 or early 2027. Check csrc.nist.gov for the current state.
- **Why it exists:** signatures and public keys are much smaller than ML-DSA. FN-DSA-512 signatures are about 666 bytes with a 897-byte public key, against 2,420 and 1,312 bytes for ML-DSA-44.
- **Why it is hard:** signing uses floating-point Gaussian sampling over NTRU lattices. That complicates constant-time implementation and validation, and NIST has said it will adjust the signing and sampling details. Verification is simple and fast.
- **Where it fits:** certificate hierarchies and bandwidth-constrained links, mainly on the verification side. Treat signing with FN-DSA as an HSM-only concern for now.
- **Ecosystem:** IETF drafts exist for FN-DSA in TLS, X.509 and COSE, all marked as waiting on FIPS 206.

| Set | Category | Public key | Signature (approx.) |
| --- | --- | --- | --- |
| FN-DSA-512 | 1 | 897 | 666 |
| FN-DSA-1024 | 5 | 1,793 | 1,280 |

**HQC (FIPS 207, code-based KEM)**

- **Status:** NIST selected HQC in March 2025 as the fifth algorithm and the only one chosen from round four. As of an October 2026 IETF draft, FIPS 207 had not been published, not even as an initial public draft. NIST had said a final standard would arrive in 2027.
- **Why it exists:** different math from ML-KEM. HQC rests on decoding quasi-cyclic codes, so a break of module lattices would not break it.
- **Cost:** larger keys and ciphertexts than ML-KEM, and slower. The TLS draft says so directly.
- **Role:** a backup, not a replacement. NIST's guidance is to keep migrating to the 2024 standards.
- **Ecosystem:** an IETF individual draft defines nine HQC-based TLS 1.3 key exchange groups (three plain, six hybrid), and its text still carries a note that it must be updated once FIPS 207 exists.

**What else is in the pipeline**

NIST runs an additional signature round for schemes with different properties, such as shorter signatures or non-lattice assumptions. Nine candidates were advanced in the sources reviewed. None of these should affect a 2026 design, but they explain why vendors talk about crypto agility.

**Planning rule**

Design interfaces so the algorithm is a negotiated parameter, not an assumption. If you do that, adding FN-DSA or HQC later is a configuration change and not a redesign.

## 9. Hybrid and composite designs

A hybrid runs a classical and a post-quantum algorithm together and combines their outputs, so the result stays secure as long as either one holds. NIST IR 8547 explicitly accommodates this, and the 2035 disallowance is not intended to apply to hybrids that pair an approved post-quantum algorithm with a quantum-vulnerable one, according to NIST's own comments on the draft and the final report.

**Why hybrids**

- ML-KEM is standardized but young. X25519 has two decades of scrutiny.
- An implementation bug in one half does not break the other.
- Hybrids protect against harvest now, decrypt later without betting everything on the new math.
- SIKE, an isogeny-based round-four candidate, was broken on a single classical PC in 2022. That is the standing reminder.

**Terminology (RFC 9794)**

| Term | Meaning |
| --- | --- |
| PQ/T hybrid | One post-quantum plus one traditional algorithm |
| Composite | Combined into one algorithm identifier, one key, one signature |
| Non-composite (parallel) | Two separate algorithms, each with its own identifiers |
| Combiner | The function that merges the two shared secrets |

**How TLS 1.3 combines secrets**

The TLS hybrid framework (RFC 9954) treats the pair as one key exchange. Shares and secrets are concatenated and fed into the normal key schedule as if they were a single (EC)DHE value. No new TLS message types are needed.

| Group | Code point | Client share (bytes) | Server share (bytes) | Shared secret order |
| --- | --- | --- | --- | --- |
| X25519MLKEM768 | 0x11EC (4588) | 1,216 = 1,184 ML-KEM ek + 32 X25519 | 1,120 = 1,088 ct + 32 X25519 | ML-KEM first, then X25519 (64 bytes) |
| SecP256r1MLKEM768 | 0x11EB (4587) | 1,249 = 65 + 1,184 | 1,153 = 65 + 1,088 | ECDHE first, then ML-KEM (64 bytes) |
| SecP384r1MLKEM1024 | 0x11ED (4589, verify in the IANA registry) | 1,665 = 97 + 1,568 | 1,665 = 97 + 1,568 | ECDHE first, then ML-KEM (80 bytes) |

The X25519MLKEM768 name lists X25519 first but puts the ML-KEM part first on the wire and in the secret. The specification says this reversal is for historical reasons. The NIST-curve groups use the ECDHE share first so that the FIPS-approved ECDH component comes first, which matters for key derivation guidance in SP 800-56C. Do not rely on a name to tell you the order, and test against a reference implementation.

**FIPS considerations**

- For the NIST-curve hybrids, the ECDH implementation must be validated, while the ML-KEM implementation need not be, per the specification's regulatory notes.
- For X25519MLKEM768, the ML-KEM implementation must be validated, because X25519 is not an approved algorithm. OpenSSL's documentation says this combination is still allowed under FIPS 140-3 because ML-KEM is approved.
- OpenSSL 3.5 offers X25519MLKEM768, X448MLKEM1024, SecP256r1MLKEM768 and SecP384r1MLKEM1024 in the default provider. X448MLKEM1024 is flagged as not FIPS-approved.

**Note on the hybrid combiner order**

An early draft of the demo script in this project concatenated the X25519 value before the ML-KEM value, in both the key shares and the combined secret. That does not match X25519MLKEM768 as specified. The version in the companion repository is fixed. Section 17 shows the correct order.

**Composite signatures**

For certificates, hybrids are harder, because a verifier that only understands one algorithm cannot validate a chain. The IETF LAMPS work on composite ML-DSA is aimed at private PKI and migration periods. Public web PKI is moving instead toward separate PQ-only trust mechanisms (section 12).

**When can hybrids go away?**

Nobody has set a date. CNSA 2.0 and NIST IR 8547 both permit pure ML-KEM, and some governments require hybrids. The practical answer is that you will run hybrids through the migration and revisit once ML-KEM has had several more years of analysis. Pure post-quantum groups are standardized in TLS drafts but are not the default anywhere you are likely to deploy.

## 10. TLS 1.3 with PQC

PQC enters TLS 1.3 in two independent places: key exchange (the key\_share extension, deployed widely) and authentication (certificates and CertificateVerify signatures, still mostly drafts and private PKI). The handshake message flow and the key schedule are otherwise unchanged.

**Handshake flow with a hybrid group**

1. **ClientHello.** supported\_groups lists X25519MLKEM768 first, then X25519 and others. key\_share carries the hybrid share (ML-KEM ek then X25519 public key, 1,216 bytes). Chrome and OpenSSL 3.5 also send a plain X25519 share so the server can fall back without a HelloRetryRequest.
2. **ServerHello.** The server picks the hybrid group, runs the encapsulation key check, encapsulates, and returns a key\_share of ML-KEM ciphertext then X25519 public key (1,120 bytes).
3. **Key schedule.** Both sides form the 64-byte concatenated secret and feed it into HKDF-Extract as the (EC)DHE input. Everything after ServerHello is encrypted with keys derived from it.
4. **EncryptedExtensions, Certificate, CertificateVerify, Finished.** Authentication is unchanged unless the server's certificate chain is PQ.
5. **Client Finished,** then application data.

**What changes and what does not**

| Element | Change with hybrid key exchange |
| --- | --- |
| Round trips | None, still 1-RTT |
| ClientHello size | Grows by about 1.2 KB, typically past one 1,500-byte packet |
| ServerHello size | Grows by about 1.1 KB |
| Key schedule | Same HKDF structure, larger (EC)DHE input |
| Certificates | Unchanged unless you deploy PQ certificates |
| Downgrade protection | Unchanged, covered by the transcript hash and Finished |
| Forward secrecy | Preserved, keys are ephemeral |
| Code points | New named groups (section 9), no new message types |

**HelloRetryRequest and the cost of guessing**

If a client offers a group in supported\_groups but sends no key share for it, a server that prefers that group replies with HelloRetryRequest and costs an extra round trip. OpenSSL 3.5 avoids this by sending shares for both the hybrid and X25519 by default. You can control it explicitly: in OpenSSL's group list, a leading asterisk marks the groups that get a key share.

**Authentication with ML-DSA**

| Item | Value |
| --- | --- |
| SignatureScheme code points | mldsa44 = 0x0904, mldsa65 = 0x0905, mldsa87 = 0x0906 |
| Status | IETF draft (-06, September 2026), in the RFC Editor queue, intended Informational |
| Certificates | RFC 9881 algorithm identifiers |
| Where it ships | Private PKI, internal service meshes, test deployments |
| Public WebPKI | Not via classic PQ X.509 chains in Chrome (section 12) |

A server that presents an ML-DSA-65 leaf and intermediate sends about 10.5 KB of keys and signatures in the Certificate message alone, plus a 3.3 KB CertificateVerify. That is why the handshake becomes multi-packet and, on TCP, may be limited by the initial congestion window (10 segments, about 14.6 KB in the first flight).

**TLS version policy**

NIST IR 8547 and OMB M-26-15 require federal agencies to support TLS 1.3 by 2 January 2030. PQC key exchange is only specified for TLS 1.3, so a TLS 1.2 endpoint cannot use ML-KEM groups.

**Testing and verifying a server**

- Use openssl s\_client with -groups X25519MLKEM768 and read the negotiated group from the output.
- In a packet capture, find the key\_share extension: a 1,216-byte client share and a 1,120-byte server share identify the hybrid.
- Confirm that your load balancer, WAF and TLS-inspection devices pass the larger ClientHello without truncation (section 13).

**Related protocols that share the design**

QUIC runs TLS 1.3 inside its CRYPTO frames, so the larger ClientHello spans multiple Initial packets (each Initial datagram must be at least 1,200 bytes). DTLS can carry the same groups; the IANA entries mark them DTLS-OK.

## 11. IPsec, SSH and other protocols

SSH is already post-quantum by default in current OpenSSH, TLS is following browsers and libraries, and IPsec is the one with the most network-engineering work left because of fragmentation.

**IPsec and IKEv2**

IKEv2 builds on RFC 9370, Multiple Key Exchanges, which lets a peer run additional key exchanges after the initial Diffie-Hellman and mix all the results into the keys. The ML-KEM profile is the IETF draft draft-ietf-ipsecme-ikev2-mlkem (revision -09, July 2026, intended Proposed Standard).

| ML-KEM set | IKEv2 transform ID | KE data, initiator / responder (bytes) |
| --- | --- | --- |
| ML-KEM-512 | 35 | 800 / 768 |
| ML-KEM-768 | 36 | 1,184 / 1,088 |
| ML-KEM-1024 | 37 | 1,568 / 1,568 |

- **Fragmentation is the issue.** IKE\_SA\_INIT messages are not IKE-fragmented under RFC 7383. With ML-KEM-768 or 1024 they can exceed typical path MTUs. The draft says implementations SHOULD NOT use them in IKE\_SA\_INIT where PMTU is unknown or restricted.
- **Recommended pattern.** Do the classical (EC)DH exchange in IKE\_SA\_INIT. Then run ML-KEM as an additional exchange in IKE\_INTERMEDIATE (RFC 9242), which can be fragmented, or in CREATE\_CHILD\_SA or IKE\_FOLLOWUP\_KE. All results are mixed into the keys.
- **ML-KEM-512** may be used in IKE\_SA\_INIT as a quantum-resistant-only exchange because it fits.
- **Stopgap that already works:** post-quantum preshared keys (RFC 8784) mix a high-entropy PSK into the Child SA keys. This protects against a CRQC today if the PSK is distributed securely and rotated.
- **Impact on tunnels** is low. IKE runs rarely, tunnels run for hours, and ESP data is unchanged.

**SSH**

| Version | Change |
| --- | --- |
| OpenSSH 9.0 (2022) | sntrup761x25519-sha512 became the default |
| OpenSSH 9.9 | Added mlkem768x25519-sha256 |
| OpenSSH 10.0 (9 April 2025) | mlkem768x25519-sha256 became the default; finite-field DH disabled by default in the server |
| OpenSSH 10.1 | Prints a warning when a connection does not use a post-quantum key exchange; controlled by WarnWeakCrypto |

Both algorithms are hybrids. SSH host keys and user keys are still classical signatures, so SSH is protected against harvest now, decrypt later but not yet against a future forger of host keys. Network gear matters here: if your routers and switches run an old SSH server, an admin's OpenSSH 10.1 client will warn on every connection.

**Other protocols, briefly**

| Protocol or product | PQC state to check |
| --- | --- |
| HTTPS on CDNs and browsers | Hybrid key exchange on by default in major browsers; about half of human web traffic on one large CDN in 2025 |
| QUIC and HTTP/3 | Same TLS 1.3 groups |
| WireGuard | No standard PQ handshake; use a PQ-capable wrapper or a separate overlay and verify the vendor |
| Messaging apps | Some deployed hybrid or PQ ratchets; vendor-specific |
| DNSSEC | Signature size is the open problem; no standard PQ algorithm yet |
| S/MIME and CMS | ML-KEM and ML-DSA identifiers are in IETF LAMPS work |
| Code signing and secure boot | LMS and XMSS now (CNSA 2.0), ML-DSA next |

**Network gear check**

Ask each vendor four questions: which PQ groups the management plane supports, whether the data-plane VPN supports multiple key exchanges, the release that ships it, and whether it is FIPS-validated.

## 12. PKI and certificates

The public web will not move to post-quantum X.509 chains. Chrome announced on 27 February 2026 that it has no immediate plan to add traditional X.509 certificates with PQ algorithms to its root store, and is instead developing Merkle Tree Certificates (MTCs). Private PKI is where classic PQ certificates arrive first.

**The size problem**

A typical TLS handshake today sends a chain of two or three certificates plus Certificate Transparency (CT) proofs. Every signature and public key in that chain grows once it becomes post-quantum.

| Algorithm | Public key | Signature | Key plus signature per certificate |
| --- | --- | --- | --- |
| ECDSA P-256 | 64 | about 64 | about 128 |
| ML-DSA-44 | 1,312 | 2,420 | 3,732 |
| ML-DSA-65 | 1,952 | 3,309 | 5,261 |
| FN-DSA-512 | 897 | about 666 | about 1,563 |
| SLH-DSA-128s | 32 | 7,856 | 7,888 |

An ML-DSA-65 leaf plus one intermediate adds about 10.5 KB, and a leaf plus two intermediates about 15.8 KB, before CT signatures, names and extensions. That is large enough to spill past the TCP initial window and to change handshake latency on lossy links.

**Where each path stands**

| Path | State as of December 2026 |
| --- | --- |
| ML-DSA in X.509 (RFC 9881) | Published, October 2025 |
| FN-DSA in X.509 | IETF LAMPS draft, waiting on FIPS 206 |
| ML-DSA in TLS 1.3 | IETF draft |
| PQ X.509 in the Chrome root store | No immediate plan |
| PQ X.509 for private PKI in Chrome | Chrome expected to support it in 2026 |
| Merkle Tree Certificates | IETF PLANTS working group; Chrome and Cloudflare feasibility study underway |
| Chrome Quantum-resistant Root Store | Phase 3 (Q3 2027): onboarding requirements for additional MTC-only CAs to be finalized |

**How Merkle Tree Certificates work**

A CA signs one tree head that represents potentially millions of certificates. The certificate sent to the browser is a short inclusion proof against that tree, not a chain of signatures. Because the transparency log and the issuance tree are the same structure, issuance without public logging is impossible, and the CT overhead disappears from the handshake. During Chrome's experiment every MTC connection is backed by a traditional X.509 certificate as a fail-safe.

**What to do in an enterprise or service-provider network**

1. **Inventory first.** List every CA, root, intermediate, leaf, SSH host key and code-signing key (section 15).
2. **Private PKI is yours to modernize.** Pick an HSM and CA product that supports ML-DSA and verify that your clients (OS trust stores, VPN clients, IoT, printers, network OS) can parse and validate it. Pilot on an isolated issuing CA.
3. **Do not wait on public CAs.** Public certificates stay classical for now, and the key exchange is where you gain protection today.
4. **Plan root lifetimes.** A new private root issued in 2027 may need to be trusted into the 2040s. Consider ML-DSA-65 or 87 and a dual-root or hybrid transition.
5. **Long-lived embedded trust.** Anything that burns a public key into hardware or firmware today should carry a PQ or hash-based key.
6. **Revocation and automation.** Larger objects make OCSP and CRLs heavier. ACME-based, short-lived certificates reduce that burden and are the direction Chrome's design takes.

**Mixed-mode migration patterns**

| Pattern | How it works | Trade-off |
| --- | --- | --- |
| Parallel hierarchies | Run a classical and a PQ CA in parallel, serve whichever the client supports | Double operational load; clean separation |
| Composite certificates | One certificate, two signatures, both must verify | Needs client support; hides failures of one algorithm |
| Dual-certificate TLS | Server offers a classical and a PQ certificate, client picks | Needs TLS support for multiple certificates |
| Short-lived leaf certificates | Rotate frequently, PQ at the leaf only | Does not fix a classical root |

## 13. Network engineering impact

The cost of PQC on a network is bytes, not CPU. Key exchange adds about 2.3 KB to a handshake, PQ certificates add 10 KB or more, and the failures you will see are middleboxes and MTU limits, not slow math.

**Byte budget, per handshake**

| Component | Classical | Post-quantum | Delta |
| --- | --- | --- | --- |
| Client key share | 32 B (X25519) | 1,216 B (X25519MLKEM768) | +1,184 B |
| Server key share | 32 B | 1,120 B | +1,088 B |
| Key exchange total | 64 B | 2,336 B | about 36x |
| Leaf plus one intermediate, keys and signatures | about 256 B (P-256) | about 10,522 B (ML-DSA-65) | +10.3 KB |
| CertificateVerify | about 64 B | 3,309 B (ML-DSA-65) | +3.2 KB |

Key exchange alone changes a handshake by a couple of kilobytes. Certificates change it by an order of magnitude more.

**Where it breaks**

| Symptom | Cause | Check or fix |
| --- | --- | --- |
| Connections to some sites hang or reset after enabling a new client | A middlebox or server cannot handle a ClientHello over about 1.5 KB or one split across packets | Test with a capture; update or bypass the device; as a stopgap disable the hybrid group on that path |
| ClientHello reassembly failures on TCP | Appliances that parse only the first segment | Vendor patch; do not disable PQ globally |
| QUIC handshakes slow or fail | The ClientHello spans several Initial packets and the path drops fragments | Verify UDP MTU handling and load balancer QUIC support |
| IKEv2 tunnels fail to establish | IKE\_SA\_INIT too large for the path, fragmentation blocked | Use ML-KEM in IKE\_INTERMEDIATE, enable RFC 7383 support, check PMTU |
| TLS inspection breaks | The inspecting proxy does not know the group and either strips it or fails | Check vendor PQ support; see below |
| Higher first-flight latency on lossy links | Larger flights exceed the initial congestion window | Measure; tune the initial window; use session resumption |

**TLS inspection and proxies**

A proxy that terminates TLS decides which groups the client sees. If it supports PQ on the client side, the client is protected to the proxy. If the proxy talks classical to the origin, that leg is not. For a security architecture this means: inventory each TLS hop, and track PQ coverage per hop, not per application.

**Capacity and performance**

- **Throughput:** AES-GCM or ChaCha20-Poly1305 bulk encryption is unchanged.
- **Handshake CPU:** ML-KEM is typically faster than ECDH in software. The server's cost per connection does not rise noticeably.
- **Signing:** ML-DSA verification is fast. Signing cost matters on CA and signing services, not on web servers.
- **Memory:** per-connection state during the handshake grows by a few kilobytes.
- **Logging, IDS and DPI:** rules that match on handshake size or fixed field offsets will need updates.

**Hardware and key management**

HSMs, TPMs and smart cards must support the new algorithms or sit behind a software signer. Ask for the FIPS 140-3 validation status of the ML-KEM and ML-DSA modules, and for a firmware upgrade path.

**Pre-deployment test plan**

1. Lab: capture ClientHello and ServerHello with and without the hybrid group.
2. Compatibility sweep: every inspection device, load balancer, WAF, CDN, proxy and VPN concentrator in the path.
3. MTU and fragmentation tests on each WAN type (MPLS, IPsec, GRE, satellite, mobile).
4. Canary: enable on a small share of clients and compare handshake failure rate and latency.
5. Roll out with a documented rollback (disable the hybrid group in the client or server group list).

## 14. Policy and timelines

The dates that matter are 2030 (deprecation begins and federal high-value systems must have PQ key establishment) and 2035 (quantum-vulnerable public-key algorithms are disallowed under NIST guidance). Vendors selling to government will be asked for evidence well before that.

**NIST IR 8547, final 27 October 2026**

- It replaces the November 2024 initial public draft, which was withdrawn the same day.
- NIST will deprecate quantum-vulnerable public-key algorithms after 2030 and disallow them under NIST standards and guidelines after 2035.
- One reading of the final text is that the 2024 draft left 128-bit-strength signature algorithms (P-256, RSA-3072, Ed25519) with no deprecation step, and the final report deprecates them after 2030 as well. Check the report's tables for your algorithms.
- NIST names ML-KEM-768 as the default key-establishment parameter set and expects TLS to be an early focus.
- Hybrid combinations are accommodated, and the 2035 disallowance is not intended to apply to hybrids that pair an approved PQ algorithm with a quantum-vulnerable one (report sections 3.2.1 and 4.1.2, as summarized by a trade publication; read the text).
- Symmetric algorithms such as AES and approved hashes are not part of the replacement plan.

**What the status words mean (SP 800-131A definitions)**

| Status | Meaning | Practical effect |
| --- | --- | --- |
| Acceptable | Approved for use | No restriction |
| Deprecated | Use is allowed but discouraged; the user accepts the risk | You can run it, but a compliance reviewer will ask why |
| Legacy | Only to process data already protected, such as decrypting or verifying old signatures | Cannot protect new data |
| Disallowed | No longer permitted for the stated purpose | Cannot be used in a compliant system |

**Dates in one table**

| Date | Event | Source |
| --- | --- | --- |
| August 2024 | FIPS 203, 204, 205 published | NIST |
| 2 January 2030 | Federal agencies must support TLS 1.3 | OMB M-26-15 |
| 31 December 2030 | Federal high-value assets and high-impact systems must use PQ key establishment | EO 14412, OMB M-26-15 |
| After 2030 | Quantum-vulnerable algorithms deprecated | NIST IR 8547 |
| 31 December 2031 | Same systems must use PQ signatures | EO 14412, OMB M-26-15 |
| After 2035 | Quantum-vulnerable algorithms disallowed; federal migration complete | NIST IR 8547, NSM-10 |

**CNSA 2.0 (NSA, for national security systems)**

Algorithms: AES-256, SHA-384 or SHA-512, ML-KEM-1024, ML-DSA-87, and LMS or XMSS for software and firmware signing. The suite picks the highest-strength parameter sets, and the deadlines are per category.

| Category | Support and prefer from | Exclusive use by |
| --- | --- | --- |
| Software and firmware signing | 2025 | 2030 |
| Web browsers, servers and cloud services | 2025 | 2033 |
| Traditional networking (VPNs, routers) | 2026 | 2030 |
| Operating systems | 2027 | 2033 |

Treat the table as a summary from a vendor article and confirm dates against the NSA's CNSA 2.0 documents before using them in a contract.

**Other jurisdictions**

European cybersecurity agencies have high trust in HQC, according to an IETF draft. European national agencies have also published their own transition guidance, which in general prefers hybrids; confirm the current wording with each agency. If you operate across borders, check each regulator's guidance, because some require hybrids and the US documents allow pure ML-KEM.

**What to ask vendors**

| Question | Why |
| --- | --- |
| Which PQC algorithms and parameter sets does the product support, and in which release? | Determines the upgrade path |
| Is it hybrid, pure PQ, or both? | Matches your policy |
| Is the cryptographic module FIPS 140-3 validated, and does the PQ algorithm appear in the certificate? | Required in many procurement rules |
| Can the algorithm list be changed by configuration? | Crypto agility |
| What is the hardware replacement path for devices that cannot be upgraded? | NIST says systems unable to support PQC should be prioritized for replacement or retirement |

## 15. Migration playbook

Start with an inventory, fix key exchange first, protect the longest-lived secrets first, and make every cryptographic choice a configuration setting. NIST warns that previous cryptographic transitions took 10 to 20 years, so the planning window is the problem, not the algorithm.

**Phase 0: governance (weeks)**

- Name an owner and a steering group that includes network, PKI, application, procurement and legal.
- Adopt Mosca's inequality as the prioritization rule (section 2) and record the confidentiality lifetime of each data class.
- Choose target algorithms and parameter sets by policy: for most organizations ML-KEM-768 hybrid for key exchange and ML-DSA-65 for new private PKI, with ML-KEM-1024 and ML-DSA-87 where CNSA 2.0 applies.

**Phase 1: cryptographic inventory (months)**

You cannot migrate what you cannot see. Build a cryptographic bill of materials (CBOM) covering:

| Layer | What to record |
| --- | --- |
| Network protocols | TLS versions and groups, IPsec transforms and DH groups, SSH kex and host-key types, SNMPv3, RADIUS, 802.1X, MACsec |
| PKI | Roots, intermediates, leaf populations, key types, lifetimes, who issues what |
| Applications | Crypto libraries and versions, hard-coded algorithms, pinned certificates |
| Hardware | HSMs, TPMs, smart cards, network OS, load balancers, firewalls, IoT firmware |
| Data | Confidentiality lifetime, where it crosses untrusted networks, who stores a copy |
| Third parties | CDN, SaaS, cloud KMS, managed services and their PQ roadmaps |

Useful sources: passive TLS observation (handshake logs record the negotiated group), certificate scans, configuration management exports, and vendor questionnaires. Passive capture of handshakes is the fastest way to see where X25519 or RSA still carries sensitive traffic.

**Phase 2: prioritize**

Score each finding on two axes: data lifetime (how long it must remain secret) and exposure (does it cross an untrusted network where it can be recorded).

| Priority | Typical items | Action |
| --- | --- | --- |
| 1 | Long-lived sensitive data crossing the internet or WAN: site-to-site VPNs, backups, replication, partner links | Hybrid or PQ key exchange now |
| 2 | Browser and API traffic; admin access (SSH, management planes) | Enable hybrid groups, upgrade clients and servers |
| 3 | Long-lived signing keys: firmware, code signing, private roots | Plan hash-based or ML-DSA signing |
| 4 | Internal low-lifetime traffic | Follow vendor defaults |
| 5 | Short-lived leaf certificates | Last, after PKI and client support |

**Phase 3: pilot and fix the path (3 to 6 months)**

1. Upgrade TLS libraries to versions with hybrid groups on by default (OpenSSL 3.5 or later, current BoringSSL, a current OpenSSH).
2. Run the byte-budget and compatibility tests from section 13.
3. Turn on hybrid key exchange on internet-facing services first, using a canary.
4. For IPsec, move to a platform with RFC 9370 support and use an additional ML-KEM exchange after IKE\_SA\_INIT, or add a PQ preshared key (RFC 8784) as an interim.
5. Stand up a private ML-DSA issuing CA in a lab, and test every client class.

**Phase 4: roll out (years)**

- Move PKI roots first because they take longest to propagate, then intermediates, then leaves.
- Keep hybrid until policy allows pure PQ.
- Retire classical-only paths in the order of the deprecation dates, and track the percentage of connections that negotiate a PQ group as a KPI.

**Crypto agility checklist**

- Algorithms are named in configuration, not compiled in.
- Certificates and keys can be rotated without downtime.
- Libraries are on a patch cadence, not pinned for years.
- Protocol parsers accept messages tens of kilobytes in size.
- Logging records the negotiated algorithms for every connection.
- Every vendor contract asks for a PQC roadmap and a hardware refresh path.

**Common failure modes of migration programs**

| Failure | Prevention |
| --- | --- |
| Inventory stops at TLS | Include SSH, IPsec, code signing, firmware, SNMPv3, 802.1X |
| Waiting for PQ certificates | Key exchange does not depend on them, start there |
| Hardware that cannot be upgraded found late | Ask early; NIST says such systems should be prioritized for replacement or retirement |
| Enabling PQ without testing middleboxes | Canary and rollback plan |
| Assuming the CDN or SaaS covers you | Verify each hop, including origin pulls and internal service links |
| No metric | Track the share of PQ-protected connections and the count of unknown cryptography |

## 16. Implementation pitfalls and attacks

The math has held up so far; the realistic failures are in implementations and operations. Use a maintained, validated library, keep it patched, and do not write your own.

**Where PQC deployments go wrong**

| Class | Example | Defense |
| --- | --- | --- |
| Timing side channels | KyberSlash-class bugs: secret-dependent division in reference Kyber code, disclosed in 2023 and 2024 | Use constant-time builds and current library releases; test with timing tools |
| Floating-point signing | FN-DSA signing uses floating-point Gaussian sampling; hard to make constant-time | Keep signing in an HSM or a reviewed library |
| Fault injection | Induced faults during signing can leak key material | Hedged signing; hardware countermeasures |
| Missing input validation | Skipping the ML-KEM encapsulation key check or ciphertext length check | Follow FIPS 203 section 7 checks; require them in code review |
| Pre-standard code points | Peers using the old Kyber draft groups X25519Kyber768Draft00 (25497) and SecP256r1Kyber768Draft00 (25498) | Upgrade to the final ML-KEM groups; RFC 10024 obsoletes the old registry entries |
| Wrong combiner order or encoding | Concatenating hybrid secrets in the wrong order (a mistake an early draft of the demo script in this project made) | Test against reference vectors and interoperate with a second implementation |
| Weak randomness | VM clones, low-entropy embedded devices | Use the OS CSPRNG, validated DRBG, and reseed after clone |
| Stateful key reuse | LMS or XMSS leaf used twice after a restore or clone | State in an HSM; no snapshots; strict single-signer control |
| Static KEM keys | Reusing an encapsulation key for many sessions | Generate a fresh KEM key per handshake to keep forward secrecy |
| Cross-protocol signature reuse | The same ML-DSA key signing in unrelated protocols | Use context strings and separate keys per role |
| Downgrade | An attacker removing PQ groups from the ClientHello | TLS 1.3 transcript protection catches it at Finished, but make sure clients and servers do not silently retry without PQ on failure |
| Error handling that leaks | Distinguishing decapsulation failures | Rely on ML-KEM's implicit rejection and fail later at the key-confirmation step |

**Hybrid-specific rules from RFC 10024**

- The server MUST validate the client's encapsulation key and abort with illegal\_parameter on failure.
- The client MUST check that the ciphertext length matches the group and abort with illegal\_parameter otherwise.
- If decapsulation fails for any other reason, abort with internal\_error.
- Both sides MUST perform the ECDH validity checks, including the all-zero shared secret check for X25519.
- The TLS specification warns that its security analysis relies on the TLS 1.3 transcript, so one cannot assume a similar hybridization is secure in other protocols.

**Cryptanalysis risk to keep in view**

- **Lattice assumptions** are well studied but younger than factoring. A mathematical break of module lattices would affect ML-KEM and ML-DSA together, which is the reason to keep SLH-DSA and HQC in the portfolio and hybrids in your handshakes.
- **Quantum algorithm claims** against lattices have appeared (a 2024 preprint was withdrawn after a flaw). Treat unreviewed claims as signals to watch, not triggers to act.
- **Resource-estimate trend** is down: the qubits needed to factor RSA-2048 have fallen from about a billion (2012) to under a million (2025), with a claimed order-of-magnitude further drop in 2026. The date of a CRQC remains uncertain, and the estimates keep moving in one direction.

**Operational pitfalls for network teams**

- Disabling PQ globally to fix one broken middlebox; fix or bypass that device instead.
- Treating a green padlock as proof of PQ protection; read the negotiated group in logs.
- Forgetting out-of-band paths: backup replication, log forwarding, management networks, partner links.
- Believing that a CDN's PQ edge means the origin leg is protected; it is a separate connection.
- Letting TLS inspection hide a classical-only inner connection.

## 17. Hands-on labs

Six short labs make the numbers in this guide concrete. A separate progressive series of fifteen labs, from modular arithmetic through a from-scratch ML-KEM checked against an independent implementation, then SIS, a toy lattice signature and hash-based signatures, is on the site under Labs. The Python scripts are in the companion repository under modules/ (in each module's labs/ folder) and were run end to end while writing this guide. The OpenSSL and capture commands assume OpenSSL 3.5 or later and have not been run against your environment, so confirm each with `openssl version` and the tool's help output.

**Lab 1: measure ML-KEM sizes**

```bash
pip install kyber-py
python3 modules/10-ml-kem/labs/mlkem_sizes.py
```

Expected sizes match section 5. The timings come from a pure-Python implementation, so compare sets with each other and not with production libraries.

**Lab 2: run a hybrid X25519MLKEM768 exchange**

```bash
pip install kyber-py cryptography
python3 modules/12-pqc-protocol-integration/labs/tls13_hybrid_demo.py
```

The script builds a 1,216-byte client share and a 1,120-byte server share, derives the 64-byte secret with ML-KEM first, feeds it into the start of the TLS 1.3 key schedule, then shows two negative tests: a tampered ciphertext (implicit rejection returns a different secret, not an error) and an unreduced encapsulation key (rejected by the FIPS 203 check).

*Exercise:* swap the order of the two secrets and the two shares. Explain why a real server would fail the handshake, at which message, and why the failure appears there.

**Lab 3: see it on the wire**

```bash
openssl version
openssl list -kem-algorithms
openssl s_client -connect example.com:443 -tls1_3 -groups X25519MLKEM768 </dev/null 2>&1 | grep -i -E 'group|Protocol'
tcpdump -i any -s 0 -w pq.pcap host example.com and tcp port 443
```

Open the capture in Wireshark and apply the display filter `tls.handshake.type == 1`. In the ClientHello, find the key\_share extension and check the group value 0x11ec and the 1,216-byte key exchange length. Then compare with a connection forced to X25519 (`-groups X25519`).

*Questions to answer:* How many TCP segments does the ClientHello occupy? Did the server select the hybrid group or send a HelloRetryRequest? What is the ServerHello key share length?

**Lab 4: build a private ML-DSA certificate (OpenSSL 3.5 or later)**

```bash
openssl req -x509 -new -newkey ML-DSA-65 -keyout key.pem -out cert.pem -nodes -subj "/CN=pq-lab" -days 30
openssl x509 -in cert.pem -noout -text | grep -E 'Signature Algorithm|Public Key Algorithm'
ls -l cert.pem key.pem
openssl s_server -cert cert.pem -key key.pem -accept 4433 -www -tls1_3 -groups X25519MLKEM768 &
openssl s_client -connect localhost:4433 -tls1_3 </dev/null 2>&1 | grep -E 'Peer signature|Server certificate|group'
```

Compare the certificate size with an ECDSA P-256 certificate generated with `-newkey ec -pkeyopt ec_paramgen_curve:P-256`. Record the numbers in a table like the one in section 12.

**Lab 5: inventory exercise (no code)**

Take one application from your environment and fill in the CBOM table from section 15: protocols, groups, key types, libraries, certificate lifetimes, hardware, and the data's confidentiality lifetime. Score it with the two-axis priority table. Present the result in five minutes.

**Lab 6: IPsec sizing exercise (no code)**

For ML-KEM-768 in IKEv2, the initiator KE payload is 1,192 bytes and the responder payload is 1,096 bytes. Add the IPv4 header (20 bytes), UDP header (8) and IKE header (28) to the KE payload and compute the packet size. Then estimate the other IKE\_SA\_INIT payloads (SA proposals, nonce, NAT detection notifies; about 150 to 250 bytes together) and decide whether the initiator message fits a 1,400-byte path MTU, and where in the exchange to place ML-KEM. State what changes if the path MTU is 1,280.

**Lab answers (check yourself)**

| Lab | Key observation |
| --- | --- |
| 1 | ek 1,184, ct 1,088, ss 32 for ML-KEM-768 |
| 2 | Swapping order makes the two sides derive different handshake secrets; the first encrypted message fails to decrypt or Finished fails |
| 3 | The ClientHello exceeds one 1,500-byte packet once the 1,216-byte share and other extensions are included |
| 4 | An ML-DSA-65 certificate is several kilobytes, versus a few hundred bytes for P-256 |
| 5 | Long-lived data crossing untrusted networks ranks first |
| 6 | The KE payload alone makes about 1,248 bytes on the wire (1,192 + 28 + 28), and the other IKE\_SA\_INIT payloads push the message past 1,400, so it would be IP-fragmented. IKE\_SA\_INIT cannot be IKE-fragmented, which is why the draft recommends a later exchange |

## 18. Cheat sheets, glossary and sources

**Algorithm map**

| Job | Final standard | Default set | Pending or backup | Hybrid in protocols |
| --- | --- | --- | --- | --- |
| Key establishment | FIPS 203 ML-KEM | ML-KEM-768 (1024 for CNSA 2.0) | HQC (FIPS 207, not yet published) | X25519MLKEM768, SecP256r1MLKEM768, SecP384r1MLKEM1024 |
| General signatures | FIPS 204 ML-DSA | ML-DSA-65 (87 for CNSA 2.0) | FN-DSA (FIPS 206, draft) | Composite signatures in LAMPS drafts |
| Hash-based signatures | FIPS 205 SLH-DSA; SP 800-208 LMS and XMSS | LMS or XMSS for firmware | none | not applicable |
| Symmetric and hash | FIPS 197, FIPS 180-4 | AES-256, SHA-384 | none | not applicable |

**Size cheat sheet (bytes)**

| Algorithm | Public key or ek | Private key | Ciphertext or signature |
| --- | --- | --- | --- |
| X25519 | 32 | 32 | not applicable |
| ECDSA P-256 | 64 | 32 | about 64 |
| ML-KEM-512 | 800 | 1,632 | 768 |
| ML-KEM-768 | 1,184 | 2,400 | 1,088 |
| ML-KEM-1024 | 1,568 | 3,168 | 1,568 |
| ML-DSA-44 | 1,312 | 2,560 | 2,420 |
| ML-DSA-65 | 1,952 | 4,032 | 3,309 |
| ML-DSA-87 | 2,592 | 4,896 | 4,627 |
| SLH-DSA-128s | 32 | 64 | 7,856 |
| FN-DSA-512 | 897 | about 1,281 | about 666 |

**TLS groups and signature schemes**

| Name | Value | Notes |
| --- | --- | --- |
| X25519MLKEM768 | 0x11EC | Client 1,216 B, server 1,120 B; ML-KEM first |
| SecP256r1MLKEM768 | 0x11EB | ECDHE first |
| SecP384r1MLKEM1024 | 0x11ED (verify) | ECDHE first, 80-byte secret |
| mldsa44, mldsa65, mldsa87 | 0x0904, 0x0905, 0x0906 | Draft |
| IKEv2 ML-KEM-512, 768, 1024 | 35, 36, 37 | Draft |

**Deadlines to remember**

| Date | Item |
| --- | --- |
| 2030 | CNSA 2.0 exclusive use for software and firmware signing and traditional networking; federal key establishment deadline (31 December); NIST deprecation begins after 2030 |
| 2031 | Federal PQ signature deadline (31 December) |
| 2033 | CNSA 2.0 exclusive use for browsers, servers, cloud and operating systems |
| 2035 | NIST disallows quantum-vulnerable public-key algorithms; federal migration complete |

**Glossary**

| Term | Meaning |
| --- | --- |
| CRQC | Cryptographically relevant quantum computer |
| HNDL | Harvest now, decrypt later |
| KEM | Key encapsulation mechanism: KeyGen, Encaps, Decaps |
| ek, dk | Encapsulation (public) and decapsulation (private) keys |
| LWE, MLWE | Learning With Errors, Module-LWE: the hard problems behind ML-KEM and ML-DSA |
| NTT | Number Theoretic Transform, the fast polynomial multiplication in ML-KEM and ML-DSA |
| FO transform | Fujisaki-Okamoto transform that makes a KEM secure against chosen-ciphertext attacks |
| Implicit rejection | Decaps returns a pseudorandom secret instead of an error on a bad ciphertext |
| Hybrid (PQ/T) | PQ and traditional algorithm used together |
| Composite | Hybrid packaged as one algorithm, key and signature |
| CBOM | Cryptographic bill of materials |
| MTC | Merkle Tree Certificate, a compact certificate form based on an inclusion proof |
| Crypto agility | Ability to change algorithms by configuration without redesign |
| Mosca inequality | X + Y > Z: data lifetime plus migration time exceeds time to a CRQC |
| Deprecated, Legacy, Disallowed | NIST status terms from SP 800-131A |
| HelloRetryRequest | TLS 1.3 message asking for a different key share, costing a round trip |

**Sources opened or searched for this guide (as of 3 December 2026)**

- [NIST FIPS 203, ML-KEM](https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.203.pdf) and [NIST FIPS 204, ML-DSA](https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.204.pdf): parameter tables, algorithm numbers, randomness inputs and failure probabilities were read from these texts
- [Regev, On lattices, learning with errors, random linear codes, and cryptography](https://cims.nyu.edu/~regev/papers/qcrypto.pdf)
- [RFC 10042, hybrid ML-KEM key exchange for SSH](https://www.rfc-editor.org/info/rfc10042) and its predecessor [draft-ietf-sshm-mlkem-hybrid-kex-10](https://www.ietf.org/archive/id/draft-ietf-sshm-mlkem-hybrid-kex-10.html)
- [RFC 8446, TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446), [RFC 9370, multiple key exchanges in IKEv2](https://www.rfc-editor.org/rfc/rfc9370) and [RFC 8784, post-quantum preshared keys for IKEv2](https://www.rfc-editor.org/rfc/rfc8784)
- [NIST IR 8547, Transition to Post-Quantum Cryptography Standards](https://nvlpubs.nist.gov/nistpubs/ir/2026/NIST.IR.8547.pdf)
- [NIST announcement selecting HQC](https://www.nist.gov/news-events/news/2025/03/nist-selects-hqc-fifth-algorithm-post-quantum-encryption)
- [NIST FIPS 206 status presentation (September 2025)](https://csrc.nist.gov/presentations/2025/fips-206-fn-dsa-falcon)
- [RFC 10024, PQ/T hybrid key agreement for TLS 1.3](https://www.rfc-editor.org/rfc/rfc10024.html) and [RFC 9954, hybrid key exchange in TLS 1.3](https://www.rfc-editor.org/rfc/rfc9954.html)
- [IETF draft-preussmattsson-tls-hqckem-03](https://datatracker.ietf.org/doc/draft-preussmattsson-tls-hqckem/)
- [IETF draft-ietf-ipsecme-ikev2-mlkem-09](https://datatracker.ietf.org/doc/html/draft-ietf-ipsecme-ikev2-mlkem-09)
- [IETF draft-ietf-tls-mldsa-06](https://datatracker.ietf.org/doc/draft-ietf-tls-mldsa/) and [draft-ietf-tls-mlkem-11](https://www.ietf.org/archive/id/draft-ietf-tls-mlkem-11.html)
- [RFC 9881, ML-DSA in X.509](https://www.rfc-editor.org/info/rfc9881)
- [OpenSSH post-quantum page](https://www.openssh.com/pq.html) and [OpenSSH 10.0 release notes](https://www.openssh.com/txt/release-10.0)
- [OpenSSL EVP\_PKEY-MLX-KEM documentation](https://docs.openssl.org/master/man7/EVP_PKEY-MLX-KEM)
- [Chrome: Cultivating a robust and efficient quantum-safe HTTPS (27 February 2026)](https://blog.google/security/cultivating-a-robust-and-efficient-quantum-safe-https/?hl=en)
- [Gidney, How to factor 2048 bit RSA integers with less than a million noisy qubits](https://arxiv.org/abs/2505.15917)
- [Google Security Blog, Tracking the cost of quantum factoring](https://blog.google/security/tracking-cost-of-quantum-factori/?hl=en)
- [Cloudflare, State of the post-quantum Internet in 2025](https://blog.cloudflare.com/pq-2025)
- [Encryption Consulting, CNSA 2.0 summary](https://www.encryptionconsulting.com/education-center/what-is-cnsa-2-0/) and [NIST IR 8547 summary](https://www.encryptionconsulting.com/nist-ir-8547-final-pqc-transition/)
- [PostQuantum.com, NIST IR 8547 final](https://postquantum.com/security-pqc/nist-ir-8547-final/)

**Limits of this guide**

ML-KEM and ML-DSA parameter tables, randomness inputs and failure probabilities were checked against the text of FIPS 203 and FIPS 204. Parameter sizes for SLH-DSA and FN-DSA, the lattice and signing explanations, the hybrid combiner details beyond the TLS draft, and descriptions of KyberSlash, SIKE and WireGuard, messaging and DNSSEC status come from general knowledge and were not re-checked against primary sources in this session, apart from the ML-KEM sizes, which the lab scripts print. CNSA 2.0 dates come from a vendor summary. Treat IETF drafts as work in progress and confirm every standards status against the primary source before putting it in a requirement.
