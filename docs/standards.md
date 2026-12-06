# Standards and policy documents

Many documents sit around the algorithms: the algorithm standards themselves, guidance on using them, government timelines, and protocol specifications. This page lists the main ones, grouped by who publishes them, with what each one is for and where it is covered in this course. Statuses are as of 5 December 2026; check the linked page for the current state before relying on any of them.

**How to read the status.** *Final* means published and in force. *Draft* means public but may change. *Not yet published* means it does not exist yet.

## 1. Algorithm standards (NIST FIPS)

These define the algorithms. If you implement or validate something, these are the specifications.

| Document | What it is | Status | Covered in |
| --- | --- | --- | --- |
| [FIPS 203](https://csrc.nist.gov/pubs/fips/203/final) | ML-KEM, the lattice key-encapsulation mechanism (from Kyber). | Final, August 2024 | [Module 10](/modules/10-ml-kem/) |
| [FIPS 204](https://csrc.nist.gov/pubs/fips/204/final) | ML-DSA, the lattice digital signature (from Dilithium). | Final, August 2024 | [Module 11](/modules/11-post-quantum-digital-signatures/) |
| [FIPS 205](https://csrc.nist.gov/pubs/fips/205/final) | SLH-DSA, the stateless hash-based signature (from SPHINCS+). | Final, August 2024 | [Module 11](/modules/11-post-quantum-digital-signatures/) |
| FIPS 206 | FN-DSA, the compact lattice signature (from Falcon). | Draft; final expected late 2026 or early 2027 | [Module 11](/sigs/05-fn-dsa.html) |
| FIPS 207 | HQC, the code-based backup key-encapsulation mechanism. | Not yet published as of an October 2026 IETF draft | [Module 11](/sigs/06-hqc.html) |
| [NIST SP 800-208](https://csrc.nist.gov/pubs/sp/800/208/final) | Stateful hash-based signatures, LMS and XMSS. Requires careful state handling, typically inside a validated hardware module. | Final (2020) | [Guide](/guide/) |

NIST tracks all of these on its [post-quantum cryptography project page](https://csrc.nist.gov/projects/post-quantum-cryptography).

## 2. Guidance on using the algorithms (NIST)

| Document | What it is | Status | Covered in |
| --- | --- | --- | --- |
| [NIST SP 800-227](https://csrc.nist.gov/pubs/sp/800/227/final) | *Recommendations for Key-Encapsulation Mechanisms.* How to use a KEM safely: definitions, properties, combining KEMs, and key establishment built from them. | Final, September 2025 | [Module 10](/modules/10-ml-kem/) |
| [NIST IR 8547](https://csrc.nist.gov/pubs/ir/8547/final) | *Transition to Post-Quantum Cryptography Standards.* The plan for retiring quantum-vulnerable algorithms (RSA, elliptic curves, finite-field Diffie-Hellman) and moving to the new ones, with dates: quantum-vulnerable algorithms deprecated after 2030 and disallowed after 2035. | Final, 27 October 2026 | [Guide: policy and deadlines](/guide/) |
| [NIST SP 1800-38 (NCCoE)](https://www.nccoe.nist.gov/crypto-agility-considerations-migrating-post-quantum-cryptographic-algorithms) | *Migration to Post-Quantum Cryptography.* A practice-guide series from the National Cybersecurity Center of Excellence with interoperability and performance testing. | Several volumes, at different stages; check the NCCoE page | [Guide: migration](/guide/) |

## 3. Validation and testing (NIST)

| Document or program | What it is | Covered in |
| --- | --- | --- |
| [ACVP and the ACVP-Server vectors](https://github.com/usnistgov/ACVP-Server) | The protocol and public sample test vectors used to check that an implementation computes the standard's function. | [Module 13, lab 25](/labs/lab25-acvp-known-answer-tests.html) |
| [CMVP](https://csrc.nist.gov/projects/cryptographic-module-validation-program) | The Cryptographic Module Validation Program: evaluates a whole cryptographic module under FIPS 140-3. Validation applies to a specific module, not to an algorithm in general. | [Module 13](/modules/13-cryptographic-security-and-implementation/) |

## 4. United States policy

| Document | What it is | Covered in |
| --- | --- | --- |
| Executive Order 14412 (22 June 2026) and OMB Memorandum M-26-15 (24 June 2026) | Direct federal agencies to prioritize migration. NIST IR 8547 states that it supports their implementation. Dates include 31 December 2030 for post-quantum key establishment on high-value systems. | [Guide](/guide/) |
| NSM-10 | The 2022 National Security Memorandum that set 2035 as the target for completing federal migration. | [Guide](/guide/) |
| [NSA CNSA 2.0](https://media.defense.gov/2022/Sep/07/2003071836/-1/-1/0/CSI_CNSA_2.0_FAQ_.PDF) | The algorithm suite for US national security systems: ML-KEM-1024, ML-DSA-87, LMS or XMSS for firmware and software signing, AES-256 and SHA-384 or SHA-512. Stricter parameter choices than NIST's general guidance, with its own timeline. | [Guide](/guide/) |

## 5. Other governments and regional bodies

| Document | What it is | Covered in |
| --- | --- | --- |
| [UK NCSC: timelines for migration to post-quantum cryptography](https://www.ncsc.gov.uk/guidance/pqc-migration-timelines) | Three milestones: by 2028 discovery and a migration plan, by 2031 the highest-priority migrations, by 2035 complete. | [Guide](/guide/) |
| [EU Coordinated Implementation Roadmap for the Transition to PQC](https://digital-strategy.ec.europa.eu/en/library/coordinated-implementation-roadmap-transition-post-quantum-cryptography) | June 2025, from the NIS Cooperation Group following [Commission Recommendation (EU) 2024/1101](https://eur-lex.europa.eu/eli/reco/2024/1101/oj). Member states are asked to start by the end of 2026 and complete migration for all feasible use cases by 2035. | [Guide](/guide/) |
| [ETSI TS 103 744](https://etsi.org/deliver/etsi_ts/103700_103799/103744/01.02.02_60/ts_103744v010202p.pdf) | *Quantum-safe hybrid key establishment.* How to combine a classical key exchange with ML-KEM and derive keys from both, with named parameter sets. Version 1.2.2, February 2026. | [Module 12](/modules/12-pqc-protocol-integration/) |
| [ETSI TR 103 966](https://www.etsi.org/deliver/etsi_tr/103900_103999/103966/01.01.01_60/tr_103966v010101p.pdf) | *Deployment considerations for hybrid schemes.* A technical report (October 2024), not a specification. | [Module 12](/modules/12-pqc-protocol-integration/) |

## 6. Internet protocols (IETF)

The IETF documents (RFCs and Internet-Drafts) that put the algorithms into TLS, IKEv2, SSH, X.509 and others are many and change quickly. They have their own page, with number, title, status and what each one does: the [RFC and standards map](/protocols/05-rfc-map.html).

## Where each kind of document sits

| If you want to know... | Read |
| --- | --- |
| What exactly the algorithm computes | FIPS 203, 204, 205 (and 206, 207 when final) |
| How to use a KEM correctly | SP 800-227 |
| When you must stop using RSA and ECC | NIST IR 8547, plus your own regulator's timeline |
| What a national-security customer requires | CNSA 2.0 |
| How to combine classical and post-quantum safely | ETSI TS 103 744 and the IETF hybrid documents |
| How it appears on the wire | The [RFC map](/protocols/05-rfc-map.html) |
| Whether an implementation is trustworthy | CMVP validation, ACVP testing and review of constant-time behaviour |

## Not covered yet

National guidance from other countries (for example Germany's BSI and France's ANSSI), ISO/IEC work and sector regulations such as financial and telecom standards are not listed here because they have not been checked for this page.
