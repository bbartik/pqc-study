# SSH

OpenSSH 10.0 (April 2025) made the hybrid **mlkem768x25519-sha256** its default key exchange. The method is specified in RFC 10042 (August 2026, Informational), the published form of draft-ietf-sshm-mlkem-hybrid-kex. The sizes and formulas on this page were taken from revision -10 of that draft (February 2026), and I did not compare them line by line with the final RFC text, so check field-level details against the RFC.

## What the method does

It is the same combination as the TLS group: an ML-KEM-768 exchange and an X25519 exchange run in parallel. SSH uses its own message numbers for hybrid exchanges: **SSH_MSG_KEX_HYBRID_INIT (30)** and **SSH_MSG_KEX_HYBRID_REPLY (31)**.

| Item | Composition | Size |
| --- | --- | --- |
| C_INIT (client) | ML-KEM-768 public key C_PK2, then X25519 public key C_PK1 | 1,184 + 32 = 1,216 bytes |
| S_REPLY (server) | ML-KEM-768 ciphertext S_CT2, then X25519 public key S_PK1 | 1,088 + 32 = 1,120 bytes |
| Shared secret K | **K = SHA-256(K_PQ ‖ K_CL)**: the ML-KEM secret first, then the 32-byte X25519 secret | 32 bytes |

The sizes follow from the ML-KEM-768 sizes in FIPS 203. The draft text itself does not restate them.

## Sequence

```seq
participants: Client | Server
Client -> Server: SSH-2.0 version strings; KEXINIT lists mlkem768x25519-sha256
Server -> Client: KEXINIT: chosen algorithms, host key types
Client: Generate X25519 pair and ML-KEM-768 pair. C_INIT = ek || X (1,216 B)
Client -> Server: SSH_MSG_KEX_HYBRID_INIT: C_INIT
Server: Check C_INIT length and run the FIPS 203 encapsulation key check. Encaps(ek) gives K_PQ and ct. X25519 gives K_CL. K = SHA-256(K_PQ || K_CL).
Server: Compute exchange hash H over version strings, KEXINIT payloads, host key K_S, C_INIT, S_REPLY and K. Sign H with the host key.
Server -> Client: SSH_MSG_KEX_HYBRID_REPLY: K_S (host key), S_REPLY = ct || Y (1,120 B), signature over H
Client: Check S_REPLY length. K_PQ = Decaps(dk, ct). K_CL = X25519. K = SHA-256(K_PQ || K_CL). Recompute H and verify the host key signature.
Client, Server: Derive encryption and integrity keys from K and H (RFC 4253 key derivation)
Client -> Server: SSH_MSG_NEWKEYS
Server -> Client: SSH_MSG_NEWKEYS
---- user authentication (classical signatures today)
Client -> Server: ssh-userauth: public key signature, password or certificate
```

A failed encapsulation key check on the server, or a wrong-length S_REPLY on the client, ends the exchange with SSH_DISCONNECT_KEY_EXCHANGE_FAILED.

## Who generates, sends and computes what

| | Client | Server |
| --- | --- | --- |
| **Generates** | X25519 pair, ML-KEM-768 pair | X25519 pair; Encaps randomness |
| **Sends** | ek ‖ X | host key, ct ‖ Y, signature over H |
| **Computes** | K_PQ = Decaps, K_CL, K, H | K_PQ from Encaps, K_CL, K, H, signature |
| **Keeps** | dk, x, K | y, K |

## Authentication is separate

Host keys and user keys are still classical signatures (Ed25519, RSA, ECDSA). SSH sessions are therefore protected against harvest now, decrypt later, because the key exchange is hybrid, but a future quantum attacker could forge a host key signature and impersonate a server in a live connection. Post-quantum host-key signatures are not part of OpenSSH's defaults today.

Sources: [RFC 10042](https://www.rfc-editor.org/info/rfc10042), [draft-ietf-sshm-mlkem-hybrid-kex-10](https://www.ietf.org/archive/id/draft-ietf-sshm-mlkem-hybrid-kex-10.html), [RFC 4253](https://www.rfc-editor.org/rfc/rfc4253), [RFC 8731](https://www.rfc-editor.org/rfc/rfc8731).
