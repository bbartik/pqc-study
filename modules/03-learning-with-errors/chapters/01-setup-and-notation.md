# Setup, notation and the worked example

> **Educational and insecure.** This tutorial builds a toy Regev-style Learning With Errors encryption with tiny numbers so you can follow every step by hand. It is **not** ML-KEM. It is not secure, and nothing here may protect real data. The chapters "From LWE to ML-KEM" show what the real standard changes.

## What you will build

A public-key encryption scheme for one bit. Alice makes a key pair. Bob encrypts a bit with her public key. Alice decrypts it. All arithmetic is mod q.

## The one worked example used everywhere

| Symbol | Value | Meaning |
| --- | --- | --- |
| q | 32 | The modulus (even, so q/2 = 16 exists) |
| A | [[2, 1, 5], [4, 3, 2]] | Public matrix, 2 rows × 3 columns |
| s | [3, 5] | Alice's secret row vector |
| e | [1, −1, 2] | Alice's small error row vector |
| r | [1, 0, 1], as a column | Bob's random vector |
| m | 1 | Bob's message bit |

**Convention.** s, e and the public key b are **row vectors**, so the public key is written b = sA + e with no transposes. r is a **column vector** because A multiplies it from the left. See [transpose and orientation](/math/03-transpose-and-orientation.html) for why this is only a convention.

## The scheme at a glance

| Step | Who | Formula |
| --- | --- | --- |
| Key generation | Alice | b = (sA + e) mod q |
| Encryption | Bob | u = Ar mod q;  v = (b·r + m·q/2) mod q |
| Decryption | Alice | d = (v − s·u) mod q, then round d to the nearer of 0 and q/2 |

The same scheme as messages between the two parties:

```seq
participants: Alice | Bob
Alice: Pick secret s and small error e. Compute b = sA + e mod q.
Alice -> Bob: A and b (public key)
Bob: Pick a random r. Compute u = Ar mod q and v = b·r + m·q/2 mod q, where m is the bit.
Bob -> Alice: u and v (ciphertext)
Alice: Compute d = v - s·u mod q. This is m·q/2 plus a small leftover error.
Alice: Round d to the nearer of 0 and q/2 to read m.
```

## Who generates, knows, sends and keeps what

| | Alice | Bob | Eavesdropper |
| --- | --- | --- | --- |
| **Generates** | s, e | r | nothing |
| **Publishes / sends** | A, b | u, v | |
| **Knows** | s, e, A, b, then u, v | A, b, r, m | A, b, u, v |
| **Keeps secret** | s (and e, which she can forget) | r and m | |
| **Learns at the end** | m | nothing new | |

Notice: Alice never learns r. Bob never learns s or e. The eavesdropper sees everything marked "sends" and must recover m without s or r.

The matrix A is public. In the real standard it is not sent as a big matrix but expanded from a short seed, which saves bytes.

## Reading order

1. [Key generation](/lwe/02-key-generation.html)
2. [Encryption](/lwe/03-encryption.html)
3. [Decryption and cancellation](/lwe/04-decryption.html)
4. [Noise and decryption failure](/lwe/05-noise-and-failure.html)
5. [Interactive playground](/lwe/playground/)
