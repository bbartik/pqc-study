# Module 12: PQC Protocol Integration

**Status:** Complete  
**Estimated study time:** 6 to 8 hours

## Why this module

Algorithms only matter inside protocols. This module shows how hybrid key exchange is wired into TLS 1.3, IKEv2 and SSH, and keeps a map of the relevant RFCs.

## Prerequisites

- Module 10 (KEM interface)

## Concepts

- The hybrid X25519MLKEM768 group in TLS 1.3
- IKEv2 and SSH integration
- Key derivation, forward secrecy, authentication versus key establishment
- RFC and standards map

## Reading order

1. [TLS 1.3 and the hybrid X25519MLKEM768 group](/protocols/01-tls13-hybrid.html)
2. [IKEv2](/protocols/02-ikev2.html)
3. [SSH](/protocols/03-ssh.html)
4. [Key derivation, forward secrecy, and authentication versus key establishment](/protocols/04-keys-forward-secrecy-authentication.html)
5. [RFC and standards map](/protocols/05-rfc-map.html)

Then read [Theory](theory.html) for the summary, work through [Worked examples](worked-examples.html), do the [Exercises](exercises.html), and check [References](references.html).

## Labs

No standalone labs in this module; see the labs in neighbouring modules and the exercises.

## Completion criteria

- [ ] You can explain why hybrids concatenate shared secrets and feed them into one KDF.
- [ ] You can say what changes on the wire (message sizes) when a hybrid group is used.
- [ ] You can name the RFC or draft for each protocol integration and its status.

## Navigation

Previous: [Module 11: Post-Quantum Digital Signatures](/modules/11-post-quantum-digital-signatures/)  
Next: [Module 13: Cryptographic Security and Implementation](/modules/13-cryptographic-security-and-implementation/)  
[All modules](/modules/)
