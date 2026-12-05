# Theory: Classical Cryptography

The chapters, in order, with their opening idea. Intuition comes first in each chapter, notation second.

## [The key-exchange problem and Diffie-Hellman](/modules/02-classical-cryptography/ch-01-key-exchange-and-diffie-hellman.html)

Alice and Bob want to encrypt with a fast symmetric cipher such as AES. That needs a shared key. If they send the key in the clear, an eavesdropper copies it. Before 1976 the only answer was to meet in person or use a trusted courier.

## [RSA](/modules/02-classical-cryptography/ch-02-rsa.html)

Multiplying two primes is easy. Un-multiplying their product, **factoring**, is believed hard for large numbers. RSA builds a padlock anyone can snap shut (the public key) but only the person who knows the factors can open (the private key).

## [Elliptic curves, at a conceptual level](/modules/02-classical-cryptography/ch-03-elliptic-curves.html)

Diffie-Hellman needs a set where you can combine two elements, repeat a combination many times quickly, and not run it backwards. Integers modulo p with multiplication are one such set. Points on an elliptic curve with a geometric "addition" are another.

## [Forward secrecy, hardness assumptions, and what Shor's algorithm breaks](/modules/02-classical-cryptography/ch-04-why-quantum-breaks-it.html)

Security of RSA, Diffie-Hellman and elliptic curves rests on a belief, not a proof:
