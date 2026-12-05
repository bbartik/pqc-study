# RFC and standards map

> **Status as of 4 December 2026.** Statuses below were read from the RFC Editor and IETF datatracker pages on this date. Drafts change without notice. Before you cite anything in a requirement, open the link and confirm.

Two different bodies write the rules, and they answer different questions.

- **NIST** publishes the algorithms (FIPS 203, 204, 205, and the pending 206 and 207). A FIPS tells you what ML-KEM *is*.
- **The IETF** publishes how protocols and certificates *use* them, as RFCs. An RFC tells you which TLS group number carries ML-KEM and how the secrets are combined.

You need both. A TLS deployment cites FIPS 203 for the algorithm and an RFC for the wire format.

## Reading the status words

| Term | Meaning | Can you rely on it? |
| --- | --- | --- |
| **Internet-Draft** | A working document. It expires after about six months unless renewed and may change code points. | Not as a standard |
| **RFC Editor queue** | Approved, waiting for final editing and numbering. | Almost final, but it has no RFC number yet |
| **Proposed Standard** (Standards Track) | The usual first step for a protocol specification. It has been reviewed and approved by the IESG. | Yes, for interoperability |
| **Informational** | Published for information. It is **not** a standard, even though it is an RFC. | Useful guidance, not a binding specification |
| **IANA "Recommended: Y/N"** | A flag in a registry such as TLS Supported Groups. **N** means the IETF has made no statement either way, not that it is discouraged. | Y is a positive signal; N is silence |

An RFC number does not mean "standard". RFC 9954 and RFC 10042 below are both Informational.

## Guidance and vocabulary

| Document | Date | Status | What it gives you |
| --- | --- | --- | --- |
| [RFC 9794](https://www.rfc-editor.org/info/rfc9794) | June 2025 | Informational | Terminology for post-quantum/traditional (PQ/T) hybrid schemes, so teams use the same words |
| [RFC 9958](https://www.rfc-editor.org/rfc/rfc9958.html) | June 2026 | Informational | Post-quantum cryptography for engineers: the threat, the algorithm families, KEMs and signatures, hybrids, and impact on constrained devices and networks |

## Key establishment in protocols

### TLS 1.3

| Document | Date | Status | What it gives you |
| --- | --- | --- | --- |
| [RFC 8446](https://www.rfc-editor.org/rfc/rfc8446) | August 2018 | Proposed Standard | TLS 1.3 itself |
| [RFC 9954](https://www.rfc-editor.org/rfc/rfc9954.html) | July 2026 | Informational | Framework for hybrid key exchange in TLS 1.3. Component shares and secrets are concatenated in the order the group definition gives, with no length fields, and the result replaces the (EC)DHE input to the key schedule. Component lengths must be fixed |
| [RFC 10024](https://www.rfc-editor.org/rfc/rfc10024.html) | August 2026 | Standards Track | The three ML-KEM hybrid groups: **X25519MLKEM768 (0x11EC, IANA Recommended Y)**, SecP256r1MLKEM768 (0x11EB, N) and SecP384r1MLKEM1024 (0x11ED, N). It also obsoletes the pre-standard registry entries X25519Kyber768Draft00 (25497) and SecP256r1Kyber768Draft00 (25498) |
| [draft-ietf-tls-mlkem-11](https://www.ietf.org/archive/id/draft-ietf-tls-mlkem-11.html) | September 2026 | Draft, intended Informational | Pure ML-KEM groups MLKEM512, MLKEM768, MLKEM1024 (0x0200, 0x0201, 0x0202), all marked not Recommended. The IANA note says no consensus exists on their suitability, and its security text points implementers to the hybrids |

Practical effect: **X25519MLKEM768 is now backed by a Standards Track RFC**. Pure ML-KEM in TLS is not yet a published RFC, and the working group has deliberately not endorsed it.

### IPsec and IKEv2

| Document | Date | Status | What it gives you |
| --- | --- | --- | --- |
| [RFC 7296](https://www.rfc-editor.org/rfc/rfc7296) | 2014 | Internet Standard | IKEv2 |
| [RFC 7383](https://www.rfc-editor.org/rfc/rfc7383) | November 2014 | Proposed Standard | IKEv2 message fragmentation. It does not cover IKE_SA_INIT, which is why ML-KEM key shares there can run into MTU limits |
| [RFC 8784](https://www.rfc-editor.org/rfc/rfc8784) | June 2020 | Proposed Standard | Post-quantum preshared keys (PPK) mixed into IKEv2 keys. Deployable today, with no new algorithm |
| [RFC 9242](https://www.rfc-editor.org/rfc/rfc9242) | May 2022 | Proposed Standard | The IKE_INTERMEDIATE exchange, which carries large payloads after IKE_SA_INIT |
| [RFC 9370](https://www.rfc-editor.org/rfc/rfc9370) | May 2023 | Proposed Standard | Multiple key exchanges in IKEv2: run extra key exchanges and mix all results |
| [draft-ietf-ipsecme-ikev2-mlkem-09](https://datatracker.ietf.org/doc/html/draft-ietf-ipsecme-ikev2-mlkem-09) | July 2026 | Draft, intended Proposed Standard | ML-KEM-512, 768, 1024 as IKEv2 key exchange methods with transform IDs 35, 36 and 37 |

Practical effect: IKEv2 is the one protocol here whose ML-KEM profile is still a draft. Until it is an RFC, rely on RFC 8784 PPKs for a standards-based quantum-resistant option and check what your vendor implements.

### SSH

| Document | Date | Status | What it gives you |
| --- | --- | --- | --- |
| [RFC 4253](https://www.rfc-editor.org/rfc/rfc4253) | 2006 | Proposed Standard | SSH transport layer |
| [RFC 8731](https://www.rfc-editor.org/rfc/rfc8731) | February 2020 | Proposed Standard | Curve25519 key exchange for SSH, the classical half of the hybrid |
| [RFC 10042](https://www.rfc-editor.org/info/rfc10042) | August 2026 | Informational | The published form of draft-ietf-sshm-mlkem-hybrid-kex: hybrid ML-KEM key exchange for SSH, including mlkem768x25519-sha256 |

The [SSH chapter](/protocols/03-ssh.html) was written from draft revision -10, the last draft before publication. I did not compare the RFC text line by line with that draft. Use the RFC for any field-level detail.

## Certificates, signatures and message formats

| Document | Date | Status | What it gives you |
| --- | --- | --- | --- |
| [RFC 9881](https://www.rfc-editor.org/info/rfc9881) | October 2025 | Proposed Standard | ML-DSA algorithm identifiers for X.509 certificates and CRLs, with the signature, public key and private key formats |
| [RFC 9882](https://www.rfc-editor.org/info/rfc9882/) | October 2025 | Proposed Standard | ML-DSA in the Cryptographic Message Syntax (CMS) |
| [RFC 9909](https://www.rfc-editor.org/info/rfc9909) | December 2025 | Proposed Standard | SLH-DSA algorithm identifiers for X.509 |
| [RFC 9935](https://datatracker.ietf.org/doc/rfc9935/) | March 2026 | Proposed Standard | ML-KEM algorithm identifiers for X.509: ML-KEM-512, 768 and 1024, key usage and private key formats |
| [RFC 9936](https://www.rfc-editor.org/rfc/rfc9936.html) | March 2026 | Standards Track | ML-KEM in CMS, using KEMRecipientInfo |
| [RFC 9964](https://www.rfc-editor.org/subjects/ml-dsa/) | May 2026 | Status not checked | ML-DSA for JOSE and COSE (JSON and CBOR signing) |
| [RFC 10082](https://www.rfc-editor.org/info/rfc10082/) | November 2026 | Proposed Standard | Composite ML-DSA (ML-DSA combined with RSA, ECDSA or EdDSA) in CMS |
| [draft-ietf-tls-mldsa-06](https://datatracker.ietf.org/doc/draft-ietf-tls-mldsa/) | September 2026 | Draft in the RFC Editor queue, intended Informational | ML-DSA authentication in TLS 1.3: mldsa44 (0x0904), mldsa65 (0x0905), mldsa87 (0x0906) in CertificateVerify, with an empty context string. The datatracker showed it held in the queue when I checked |
| [RFC 8554](https://www.rfc-editor.org/rfc/rfc8554) | April 2019 | Informational | LMS, a stateful hash-based signature |
| [RFC 8391](https://www.rfc-editor.org/rfc/rfc8391) | May 2018 | Informational | XMSS, a stateful hash-based signature |

There is also a composite ML-DSA document for X.509 in the same IETF working group (LAMPS). I could not confirm its RFC number from a primary source, so confirm it on the datatracker before citing it.

Not yet covered here because their status was not confirmed: HQC key exchange in TLS (an individual draft, [draft-preussmattsson-tls-hqckem](https://datatracker.ietf.org/doc/draft-preussmattsson-tls-hqckem/)), post-quantum HPKE, and FN-DSA documents, which wait on FIPS 206.

## How the picture changed in 2026

| Item | What the earlier study material said | Now |
| --- | --- | --- |
| X25519MLKEM768 in TLS | IETF draft (draft-ietf-tls-ecdhe-mlkem, revision -05, May 2026) | **RFC 10024**, August 2026, Standards Track |
| ML-KEM hybrid in SSH | IETF draft -10 | **RFC 10042**, August 2026, Informational |
| ML-DSA in TLS | Draft -05, July 2026 | Draft -06, September 2026, in the RFC Editor queue |

If a status you remember is more than a few months old, look it up again.

## What to cite in a requirement

| You are specifying | Cite |
| --- | --- |
| The algorithm | The FIPS: 203 for ML-KEM, 204 for ML-DSA, 205 for SLH-DSA |
| TLS key exchange | RFC 10024 for the group, RFC 9954 for the hybrid framework |
| Certificates | RFC 9881 (ML-DSA), RFC 9909 (SLH-DSA), RFC 9935 (ML-KEM) |
| IPsec | RFC 9370 plus RFC 8784 now; the ML-KEM draft only once it is an RFC |
| SSH | RFC 10042 |
| Vocabulary and migration reading | RFC 9794 and RFC 9958 (informational) |

Do not cite a draft as if it were a standard. If you must depend on one, name the exact revision and note that it may change.

## Where to check status yourself

- **RFC Editor:** `rfc-editor.org/info/rfcNNNN` shows the date, status and whether a newer RFC updates or obsoletes it.
- **IETF datatracker:** `datatracker.ietf.org/doc/<draft-name>/` shows a draft's latest revision and whether it has become an RFC.
- **IANA registries:** TLS Supported Groups and the IKEv2 Transform Type 4 registry hold the authoritative code points and the Recommended flag.

## Check yourself

1. Which RFC defines the X25519MLKEM768 TLS group, and is it a standard?
2. Is RFC 9954 a Standards Track document?
3. What does "Recommended: N" in the IANA TLS groups registry mean?
4. Which protocol here still has its ML-KEM profile only as a draft?

Answers: (1) RFC 10024; yes, Standards Track. (2) No, it is Informational. (3) The IETF has made no statement either way; it is not a warning. (4) IKEv2.
