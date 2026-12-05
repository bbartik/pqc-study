# Encryption

> **Educational and insecure.** Regev-style toy, not ML-KEM. *Related lab: [Lab 5](/labs/lab05-lwe-encrypt.html).*

Bob has Alice's public A and b, a message bit m = 1, and picks a random column vector r = [1, 0, 1].

## Why Bob picks a random r

If Bob encrypted the same bit the same way every time, an eavesdropper could recognise repeats. The random vector r makes each ciphertext different. It also gives Bob a way to combine the columns of A and the entries of b, so that the secret s can be cancelled later. Without r there would be nothing for Alice to "undo".

For the toy, r has entries 0 or 1 (a "small" vector). Small matters: the noise in decryption grows with r (chapter on noise).

## Step 1: compute u = Ar mod q

A is 2 × 3 and r is 3 × 1, so Ar is 2 × 1. Each entry is a dot product of a row of A with r.

- Row 1 of A is [2, 1, 5]: 2×1 + 1×0 + 5×1 = 2 + 0 + 5 = **7**
- Row 2 of A is [4, 3, 2]: 4×1 + 3×0 + 2×1 = 4 + 0 + 2 = **6**

Ar = [7, 6]. Both are below 32, so **u = [7, 6]**.

## Step 2: compute b·r

b = [27, 17, 27] and r = [1, 0, 1]:

27×1 + 17×0 + 27×1 = 27 + 0 + 27 = **54**.

## Step 3: add the message

A bit is encoded at one of two positions on the circle of 32 points: bit 0 at position 0 and bit 1 at position q/2 = 16, half way around.

m·q/2 = 1 × 16 = **16**.

## Step 4: compute v mod q

v = (b·r + m·q/2) mod 32 = (54 + 16) mod 32 = 70 mod 32 = 70 − 64 = **6**.

## What Bob sends

**(u, v) = ([7, 6], 6).** He keeps r and m. He never learned s or e.

## Why u and v use the same r

u = Ar mixes r with A. v = b·r mixes r with b, and b was built from A and s. Because the same r appears in both, the next chapter shows the secret terms in v can be cancelled by something computed from u. If Bob used different vectors, the terms would not line up and nothing would cancel.
