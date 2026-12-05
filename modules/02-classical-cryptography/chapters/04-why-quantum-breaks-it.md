# Forward secrecy, hardness assumptions, and what Shor's algorithm breaks

**Why this chapter.** This is the hinge of the whole course. It states what classical public-key cryptography assumed, which assumption quantum computers remove, and what survives. Everything after this module is a replacement for the broken part.

## Hardness assumptions

Security of RSA, Diffie-Hellman and elliptic curves rests on a belief, not a proof:

| Scheme | Assumed hard problem |
| --- | --- |
| RSA | Factoring n = pq |
| Diffie-Hellman | Discrete logarithm modulo a prime |
| Elliptic-curve DH and signatures | Discrete logarithm on a curve |

"Believed hard" means decades of effort have found no polynomial-time classical algorithm. Lattice-based cryptography (module 3 onward) rests on a different belief of the same kind.

## Period finding

All three problems hide a **period**. For factoring, the sequence a, a², a³, … mod N repeats with period r (the order of a). Knowing r gives factors: if r is even, gcd(a^(r/2) ± 1, N) are usually nontrivial. Example: N = 15, a = 7 has powers 7, 4, 13, 1, so r = 4, a² = 4, and gcd(3, 15) = 3, gcd(5, 15) = 5. [Lab 22](/labs/lab22-order-finding-and-shor.html) does this arithmetic and shows it fail for some a, such as a = 14 = −1 mod 15, where it has to try another a.

Finding r is the hard step on a classical computer. **Shor's algorithm** (Shor 1997) finds the period on a quantum computer using the quantum Fourier transform, in time polynomial in the number of bits of N. The same idea finds discrete logarithms, in finite fields and on elliptic curves. This is not a faster brute force; it changes the complexity class of the problem.

## What breaks, and what does not

| Primitive | Effect of a large quantum computer |
| --- | --- |
| RSA, finite-field DH, elliptic curves | Broken in polynomial time (Shor). Must be replaced |
| Symmetric ciphers (AES) and hashes (SHA-2, SHA-3) | Grover's algorithm gives a quadratic speedup at most, so larger key and output sizes restore the margin. Not broken |

So post-quantum cryptography is mainly about replacing public-key key exchange and signatures. ML-KEM replaces the key exchange; ML-DSA, SLH-DSA and FN-DSA replace the signatures.

## Forward secrecy

A key exchange has **forward secrecy** if stealing a long-term key later does not reveal past sessions. Ephemeral Diffie-Hellman gives it: each session uses fresh secrets that are deleted after the handshake. If a recording of the traffic is kept, there is no long-term key whose theft would unlock it.

## Harvest now, decrypt later

An attacker can record encrypted traffic today and decrypt it when a large quantum computer exists. Forward secrecy does not help against this: the recorded ephemeral exchange itself is breakable by Shor. That is why key exchange is migrated first, before any such machine is known to exist, whenever the data must stay secret for years. The guide (chapter 2, [the quantum threat](/guide/02-the-quantum-threat.html)) covers timelines and status.

## What the next modules supply

A replacement must offer the same interface, "agree on a secret over a public channel", from a problem with no known quantum shortcut. The next modules build it from lattices: module 3 introduces learning with errors, and module 10 assembles ML-KEM.

## Educational, not standardized

The lab simulates only the classical number theory around Shor's algorithm. It contains no quantum computation and does not factor anything a classical computer could not already factor.
