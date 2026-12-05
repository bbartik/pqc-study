# IKEv2

IKEv2 (RFC 7296) negotiates the keys for IPsec tunnels. ML-KEM is added with **RFC 9370, Multiple Key Exchanges**, which lets the peers run several key exchanges and mix every result into the keys. The ML-KEM profile is the IETF draft draft-ietf-ipsecme-ikev2-mlkem. Its transform IDs are 35, 36 and 37 for ML-KEM-512, 768 and 1024.

## Why IKEv2 is different from TLS

An IKE_SA_INIT exchange is a single UDP request and response, and its messages are not IKE-fragmented (RFC 7383 fragmentation applies to later, encrypted messages). A 1,184-byte ML-KEM-768 key plus headers, nonces and proposals can exceed a typical path MTU, so the draft advises against putting ML-KEM-768 or ML-KEM-1024 in IKE_SA_INIT where the path MTU is unknown. The recommended pattern: **classical key exchange in IKE_SA_INIT, ML-KEM in IKE_INTERMEDIATE** (RFC 9242), which can be fragmented.

## Sequence

```seq
participants: Initiator | Responder
Initiator: Generate X25519 pair. SA proposal lists X25519 plus an additional key exchange, ML-KEM-768 (transform ID 36).
Initiator -> Responder: IKE_SA_INIT: SAi1, KEi (X25519 public), Ni (nonce)
Responder: Choose proposal. Generate X25519 pair. ss_x = X25519 shared value.
Responder -> Initiator: IKE_SA_INIT response: SAr1, KEr (X25519 public), Nr (nonce)
Initiator, Responder: Both derive SKEYSEED from the DH value and the nonces, then SK_d, SK_ai, SK_ar, SK_ei, SK_er
---- IKE_INTERMEDIATE: encrypted and integrity protected, may be fragmented
Initiator: Generate ML-KEM-768 pair (ek 1,184 B, dk).
Initiator -> Responder: IKE_INTERMEDIATE: KEi(1) = ek (1,184 B)
Responder: Check ek. Encaps(ek) gives ss_pq and ct (1,088 B).
Responder -> Initiator: IKE_INTERMEDIATE response: KEr(1) = ct (1,088 B)
Initiator: ss_pq = Decaps(dk, ct)
Initiator, Responder: Both mix ss_pq with the previous SK_d through the negotiated PRF and re-derive the keys
---- authentication (unchanged by ML-KEM)
Initiator -> Responder: IKE_AUTH: identity, AUTH (signature or PSK), child SA proposals
Responder -> Initiator: IKE_AUTH response: identity, AUTH, child SA
```

The key point is that **each additional exchange updates the keys**: an attacker must break every exchange that took place to recover the final keys. The first exchange (X25519) protects the IKE_INTERMEDIATE messages, and the final keys depend on both secrets.

## Who generates, sends and computes what

| | Initiator | Responder |
| --- | --- | --- |
| **Generates** | X25519 pair; later an ML-KEM-768 pair | X25519 pair; Encaps randomness |
| **Sends** | X25519 public in KEi; ek in KEi(1) | X25519 public in KEr; ct in KEr(1) |
| **Computes** | DH value; ss_pq = Decaps(dk, ct) | DH value; ss_pq from Encaps |
| **Validates** | ct length | ek (FIPS 203 check); aborts the exchange on failure |

The draft also calls out implicit rejection: a bad ciphertext yields a different key rather than an error, and the authentication step later fails.

## Stopgap that already works: post-quantum preshared keys

RFC 8784 mixes a high-entropy pre-shared key into the keys. That protects tunnels against a future quantum attacker today, if the PPK is distributed securely and rotated. It is not a substitute for key exchange everywhere, because of the key distribution problem.

## Operational impact

IKE runs rarely and tunnels live for hours, so CPU is not the issue. The failures you will see are fragmentation and firewalls that drop large UDP messages. Test the path before turning ML-KEM on.

Sources: [RFC 9370](https://www.rfc-editor.org/rfc/rfc9370), [RFC 9242](https://www.rfc-editor.org/rfc/rfc9242), [RFC 8784](https://www.rfc-editor.org/rfc/rfc8784), [draft-ietf-ipsecme-ikev2-mlkem](https://datatracker.ietf.org/doc/draft-ietf-ipsecme-ikev2-mlkem/).
