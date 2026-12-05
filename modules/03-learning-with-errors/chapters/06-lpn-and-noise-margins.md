# Why errors make solving hard: LPN and noise margins

**Why this chapter.** Chapters 1 to 5 built LWE and showed it works. This chapter answers the question underneath: why does adding a *small* error turn an easy problem into a hard one? It uses the simplest version of the idea (over bits), and an analogy from signalling that network engineers already know.

## Without errors, linear algebra wins

Module 1 solved a linear system by Gaussian elimination. With no noise, n independent equations give the secret every time, however large n is. The cost is polynomial.

## Learning Parity with Noise (LPN)

LPN is LWE with modulus 2. The secret s is a string of n bits. Each sample is a random bit string a and the bit b = ⟨a, s⟩ mod 2, **flipped with probability τ**. Without flips, elimination over GF(2) (arithmetic where 1 + 1 = 0) returns s. With τ = 1/8:

- Take n = 8 samples and solve. The answer is correct only if none of the 8 samples was flipped. That has probability (1 − τ)⁸ = 0.344; in [lab 27](/labs/lab27-lpn-and-noise-margins.html) elimination was right about 35 percent of the time.
- You cannot tell a good solution from a bad one by looking at it, only by testing it against many more samples.
- Guessing an error-free subset costs about 1/(1 − τ)ⁿ attempts, **exponential in n**. For n = 8 this is trivial; for n in the hundreds it is not.

Row operations are what hurt: adding two noisy equations adds their errors, so errors accumulate instead of cancelling. Elimination, which is perfect for exact data, is the wrong tool for noisy data.

## The same idea with big numbers: LWE

LWE replaces bits by integers mod q and flips by small integer errors (module 3). The two problems are close relatives. Blum, Kalai and Wasserman (2003) gave the best-known sub-exponential algorithm for LPN, still far from polynomial.

## A signalling analogy: PAM2 and PAM4

A receiver reading a symbol sees the level plus noise and picks the nearest level. A decision is wrong when the noise exceeds **half the gap** between neighbouring levels, the noise margin.

- PAM2 with levels −3 and +3: margin 3.
- PAM4 with levels −3, −1, +1, +3 at the same peak amplitude: margin 1.

At noise standard deviation σ = 1 the lab computes symbol error rate 0.0013 for PAM2 and 0.2380 for PAM4. More levels per symbol means more bits per symbol and a much smaller margin. A simulation with 200,000 symbols agrees with the formula.

**LWE decryption is a PAM2 decision on a circle.** Each message bit is stored at 0 or ⌊q/2⌋ ≈ 1664, and the decryptor picks the nearer of the two. The gap is about q/2, so the margin is q/4 = 832 (module 3, chapter 5). Decryption succeeds while the accumulated noise stays below 832. This is exactly the noise budget of the earlier chapters.

The security tension is now visible in one picture: **more noise** makes the attacker's job harder (errors defeat elimination) and **less noise** keeps the receiver inside the margin. Parameter sets are chosen between the two, with a decryption-failure probability small enough to ignore.

## Educational, not standardized

LPN is shown for intuition; ML-KEM does not use it. The analogy is conceptual: it is not a claim that ML-KEM's noise is Gaussian (it is a centered binomial distribution).
