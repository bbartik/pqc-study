# Theory: PQC Protocol Integration

The chapters, in order, with their opening idea. Intuition comes first in each chapter, notation second.

## [TLS 1.3 and the hybrid X25519MLKEM768 group](/protocols/01-tls13-hybrid.html)

TLS 1.3 uses the key exchange in the key_share extension. A hybrid group is a new named group whose key share carries two public values. The handshake messages and the key schedule do not change; only the contents of the key shares do.

## [IKEv2](/protocols/02-ikev2.html)

IKEv2 (RFC 7296) negotiates the keys for IPsec tunnels. ML-KEM is added with **RFC 9370, Multiple Key Exchanges**, which lets the peers run several key exchanges and mix every result into the keys. The ML-KEM profile is the IETF draft draft-ietf-ipsecme-ikev2-mlkem. Its transform IDs are 35, 36 and 37 for ML-KEM-512, 7

## [SSH](/protocols/03-ssh.html)

OpenSSH 10.0 (April 2025) made the hybrid **mlkem768x25519-sha256** its default key exchange. The method is specified in RFC 10042 (August 2026, Informational), the published form of draft-ietf-sshm-mlkem-hybrid-kex. The sizes and formulas on this page were taken from revision -10 of that draft (February 2026), and I d

## [Key derivation, forward secrecy, and authentication versus key establishment](/protocols/04-keys-forward-secrecy-authentication.html)

A KEM produces a shared secret. No protocol uses it directly as an encryption key. Each one runs it through a key derivation function together with other inputs, so keys are bound to the conversation and are different for each purpose.

## [RFC and standards map](/protocols/05-rfc-map.html)

Two different bodies write the rules, and they answer different questions.
