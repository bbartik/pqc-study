# Key derivation, forward secrecy, and authentication versus key establishment

## Symmetric key derivation: the KEM output is raw material

A KEM produces a shared secret. No protocol uses it directly as an encryption key. Each one runs it through a key derivation function together with other inputs, so keys are bound to the conversation and are different for each purpose.

| Protocol | Input from the KEM | What it is mixed with | Output |
| --- | --- | --- | --- |
| TLS 1.3 | 64-byte hybrid secret as the (EC)DHE input to HKDF-Extract | Earlier secrets, then the transcript hash | Handshake and application traffic keys, IVs, exit secrets |
| IKEv2 | ss_pq from each additional exchange | Previous SK_d, nonces, negotiated PRF | SK_d, SK_a, SK_e for IKE and child SAs |
| SSH | K = SHA-256(K_PQ ‖ K_CL) | Exchange hash H, session ID | Encryption and integrity keys for each direction |

Rules that follow from this table:

- Never reuse a KEM output for two purposes.
- Never truncate it yourself.
- Use the KDF your protocol specifies.

## Why a hybrid concatenates

The two secrets are fed to the KDF together (concatenated in a fixed order). An attacker needs both component secrets to compute the output: breaking X25519 alone, or ML-KEM alone, leaves the combined key unpredictable as long as one component holds. That is the whole point of a hybrid, and it is why the order and exact encoding are fixed by the specifications. Changing the order produces keys that no peer will agree with.

## Forward secrecy

**Forward secrecy** means that recording a session and later stealing a long-term key does not let you decrypt it. It holds when the key exchange uses fresh, ephemeral keys for every session and deletes them afterwards.

- TLS 1.3 ephemeral key shares and the IKEv2 and SSH exchanges all generate new key pairs per session. The client's ML-KEM key pair is generated per handshake and thrown away.
- If a server **reused** one ML-KEM key pair for many sessions, the compromise of that dk would expose all of them. ML-KEM is chosen-ciphertext secure, so reuse is safe against active attackers in principle, but it removes forward secrecy. Do not do it in protocols.
- Forward secrecy does **not** protect against a quantum attacker who recorded a purely classical exchange: a CRQC running Shor's algorithm on the recorded public values recovers the ephemeral private key afterwards. Only a post-quantum or hybrid exchange protects recordings made today. See the [quantum threat chapter](/guide/02-the-quantum-threat.html).

## Authentication versus key establishment

These are separate jobs.

| Job | Question it answers | Quantum attack | Algorithm | Deadline pressure |
| --- | --- | --- | --- | --- |
| Key establishment | How do we get a shared secret? | Record now, decrypt later | KEM (ML-KEM), hybrid | High: already urgent |
| Authentication | Who is on the other end? | Forge a signature live, which needs a CRQC at handshake time | Signatures (ML-DSA, SLH-DSA), certificates | Medium: needed before a CRQC exists, but cannot be done retroactively |

A KEM tells you nothing about identity. In TLS the server's certificate and CertificateVerify signature provide it, and Finished confirms that both sides computed the same keys over the same transcript. In IKEv2 it is the AUTH payload, and in SSH the host key signature over H.

This is why key exchange is migrating first: a recording attack works against today's traffic, while forging an identity in real time needs the quantum computer to exist when the connection is made.

## What to take away

1. The KEM is a building block. The protocol turns its secret into keys.
2. Ephemeral KEM keys give forward secrecy; hybrids give safety against both classical and quantum breaks.
3. A KEM never authenticates. Signature migration is a separate project with different timing.

Continue with the [guide chapter on TLS](/guide/10-tls-1-3-with-pqc.html), the [IPsec and SSH chapter](/guide/11-ipsec-ssh-and-other-protocols.html), or the [cryptographic engineering path](/paths/).
