# TLS 1.3 and the hybrid X25519MLKEM768 group

TLS 1.3 uses the key exchange in the key_share extension. A hybrid group is a new named group whose key share carries two public values. The handshake messages and the key schedule do not change; only the contents of the key shares do.

## What the group is

**X25519MLKEM768**, TLS NamedGroup code point **0x11EC**, specified in RFC 10024 (August 2026, Standards Track). It combines X25519 with ML-KEM-768.

| Item | Contents | Size |
| --- | --- | --- |
| Client key share | ML-KEM-768 encapsulation key ek, then X25519 public key | 1,184 + 32 = **1,216 bytes** |
| Server key share | ML-KEM-768 ciphertext ct, then X25519 public key | 1,088 + 32 = **1,120 bytes** |
| Shared secret | ML-KEM-768 secret, then X25519 secret | 32 + 32 = **64 bytes** |

**ML-KEM comes first** in the shares and in the secret. (The ECDHE-first order applies to the P-256 and P-384 hybrid groups. The original demo script in this project got X25519MLKEM768 backwards; the fixed one is `modules/12-pqc-protocol-integration/labs/tls13_hybrid_demo.py`.)

## Sequence

```seq
participants: Client | Server
Client: Generate X25519 key pair (x, X). Generate ML-KEM-768 key pair: draw d and z, ek 1,184 B, dk 2,400 B. Keep x and dk secret.
Client -> Server: ClientHello: supported_groups X25519MLKEM768; key_share 0x11EC = ek || X (1,216 B)
Server: Check ek (FIPS 203 encapsulation key check). Encaps(ek): draw m, get ss_pq (32 B) and ct (1,088 B). Generate X25519 pair (y, Y). ss_x = X25519(y, X).
Server -> Client: ServerHello: key_share 0x11EC = ct || Y (1,120 B)
Client: ss_pq = Decaps(dk, ct). ss_x = X25519(x, Y).
Client, Server: Both compute shared = ss_pq || ss_x (64 B) and feed it into HKDF-Extract as the (EC)DHE input
---- everything below is encrypted with handshake traffic keys
Server -> Client: EncryptedExtensions, Certificate, CertificateVerify, Finished
Client -> Server: Finished
---- application data under application traffic keys
```

## Who generates, sends and computes what

| | Client | Server |
| --- | --- | --- |
| **Generates** | X25519 pair (x, X); ML-KEM-768 pair (ek, dk) from random d and z | X25519 pair (y, Y); random m for Encaps |
| **Sends** | ek ‖ X | ct ‖ Y |
| **Keeps secret** | x, dk | y, m, ss_pq, ss_x |
| **Computes** | ss_pq = Decaps(dk, ct); ss_x = X25519(x, Y) | ss_pq from Encaps; ss_x = X25519(y, X) |
| **Validates** | Length of the server share; X25519 result not all zero | ek with the FIPS 203 encapsulation key check; X25519 result not all zero |

The server aborts with an illegal_parameter alert if the encapsulation key check fails.

## What the key schedule does with the secret

TLS 1.3 (RFC 8446, section 7.1) is an HKDF chain: Early Secret → derive → **Handshake Secret** (HKDF-Extract with the (EC)DHE value as input) → derive → Master Secret. Traffic secrets for each phase come from HKDF-Expand-Label with the transcript hash. The hybrid changes only the input: **64 bytes instead of 32**. Nothing else in the schedule is different, which is the point of the design.

[Lab 11](/labs/lab11-mlkem-internals.html) shows the ML-KEM half, and the repository's `modules/12-pqc-protocol-integration/labs/tls13_hybrid_demo.py` runs the whole combination through the start of the key schedule.

## Where the authentication is

Nothing in the key exchange proves who the server is. The server proves identity with its certificate and a signature in **CertificateVerify** over the transcript hash, and **Finished** is a MAC over the transcript with keys derived from the shared secret. If an attacker tampered with the key shares, the two sides would hold different transcripts or different keys and Finished would fail. See [authentication versus key establishment](/protocols/04-keys-forward-secrecy-authentication.html).

## Why a plain X25519 share is often sent too

A client that lists X25519MLKEM768 but sends only a hybrid share forces a server that does not support it to answer with a HelloRetryRequest, costing a round trip. Chrome and OpenSSL 3.5 send a second share (X25519) so a server without the hybrid group can still answer in one round trip. The cost is a longer ClientHello.

Sources: [RFC 8446](https://www.rfc-editor.org/rfc/rfc8446), [RFC 10024](https://www.rfc-editor.org/rfc/rfc10024.html), [RFC 9954](https://www.rfc-editor.org/rfc/rfc9954.html), [FIPS 203](https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.203.pdf).
