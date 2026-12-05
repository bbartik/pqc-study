# Theory: Learning With Errors

The chapters, in order, with their opening idea. Intuition comes first in each chapter, notation second.

## [Setup, notation and the worked example](/lwe/01-setup-and-notation.html)

A public-key encryption scheme for one bit. Alice makes a key pair. Bob encrypts a bit with her public key. Alice decrypts it. All arithmetic is mod q.

## [Key generation](/lwe/02-key-generation.html)

Alice has A, s, e and q from the setup table. She computes the public key b = (sA + e) mod q.

## [Encryption](/lwe/03-encryption.html)

Bob has Alice's public A and b, a message bit m = 1, and picks a random column vector r = [1, 0, 1].

## [Decryption and the algebra of cancellation](/lwe/04-decryption.html)

Alice receives (u, v) = ([7, 6], 6). She knows s = [3, 5].

## [Noise and decryption failure](/lwe/05-noise-and-failure.html)

With q = 32, a bit-0 value sits at 0 and a bit-1 value sits at 16. The decoder splits the circle at the midpoints:

## [Why errors make solving hard: LPN and noise margins](/modules/03-learning-with-errors/ch-06-lpn-and-noise-margins.html)

Module 1 solved a linear system by Gaussian elimination. With no noise, n independent equations give the secret every time, however large n is. The cost is polynomial.
