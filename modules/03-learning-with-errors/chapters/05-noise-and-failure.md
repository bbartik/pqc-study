# Noise and decryption failure

> **Educational and insecure.** Regev-style toy, not ML-KEM. *Related lab: [Lab 7](/labs/lab07-noise-failures.html).*

## The two decoding regions

With q = 32, a bit-0 value sits at 0 and a bit-1 value sits at 16. The decoder splits the circle at the midpoints:

- Values within 8 of 0 (that is 25 to 31 and 0 to 7) decode as **0**.
- Values within 8 of 16 (that is 9 to 23) decode as **1**.
- 8 and 24 are exactly half way: a tie. This course treats a tie as a failure.

The distance from the right position to a boundary is q/4 = 8.

## The threshold

After cancellation, d = m·q/2 + e·r. So decryption succeeds when the residual error satisfies

**|e·r| < q/4**, measured in centered form.

For the worked example, e·r = 3 and 3 < 8, so it succeeds with room to spare (a margin of 5).

## What decides the size of e·r

e·r is the sum of the entries of e that r selects. With r = [1, 0, 1] it adds entries 1 and 3 of e: 1 + 2 = 3. With r = [1, 1, 1] it adds all three: 1 − 1 + 2 = 2. More ones in r means more terms in the sum, and larger entries of e make bigger terms.

Lab 7 lists all eight possible r for e = [1, −1, 2]: the noise is between −1 and 3, so none fail.

## A failing example

Change the error to e = [3, 4, 5]. Now the noise for each r is the sum of the chosen entries:

| r | e·r | Result |
| --- | --- | --- |
| [0, 0, 0] | 0 | ok |
| [0, 0, 1] | 5 | ok |
| [0, 1, 0] | 4 | ok |
| [0, 1, 1] | 9 | **fail** |
| [1, 0, 0] | 3 | ok |
| [1, 0, 1] | 8 | **fail** (tie) |
| [1, 1, 0] | 7 | ok |
| [1, 1, 1] | 12 | **fail** |

Take r = [0, 1, 1] with m = 1. Then d = 16 + 9 = 25. The distance to 16 is 9 and the distance to 0 is 7, so the decoder says **0**. The message flipped. Alice gets the wrong bit and has no warning.

## What real schemes do about it

- **Pick noise small enough** that failure is astronomically rare, but large enough that the lattice problem stays hard. There is a trade-off.
- **Add up the noise terms honestly.** In ML-KEM the residual noise has several contributions, including the extra encryption errors and the rounding from ciphertext compression. FIPS 203 reports the resulting failure probability as 2^-138.8 for ML-KEM-512, 2^-164.8 for ML-KEM-768 and 2^-174.8 for ML-KEM-1024.
- **Make failure harmless** for the protocol. ML-KEM's decapsulation check turns a failure into a different shared secret, and the handshake then fails at the key-confirmation step.

For scale: 2^-164.8 is about 1 in 10^49, which is effectively never.

## Try it

Open the [playground](/lwe/playground/), set e = [3, 4, 5], and step through different r vectors. The decoding-region and noise-threshold views show exactly where the value lands.
