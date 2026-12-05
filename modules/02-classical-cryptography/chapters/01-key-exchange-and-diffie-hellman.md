# The key-exchange problem and Diffie-Hellman

**Why this chapter.** Everything post-quantum cryptography replaces was built to solve one problem: two parties who have never met must agree on a secret over a channel that anyone can read. Knowing exactly what the old solution relied on tells you what the new one must supply.

## The problem

Alice and Bob want to encrypt with a fast symmetric cipher such as AES. That needs a shared key. If they send the key in the clear, an eavesdropper copies it. Before 1976 the only answer was to meet in person or use a trusted courier.

## Intuition: mixing paint

Paint is easy to mix and very hard to un-mix. Alice and Bob agree on a public yellow. Each adds a private colour, mixes, and sends the result across the open room. Each then adds their own private colour to what they received. Both end with yellow + Alice's colour + Bob's colour, in the same final shade. The eavesdropper saw only the two mixtures. To get the final shade she would have to un-mix one of them.

In numbers, "mixing" is raising a number to a power modulo a prime, which is easy, and "un-mixing" is the **discrete logarithm**, which is believed hard.

## The exchange, with small numbers

Public: prime p = 23 and base g = 5.

| Step | Alice | Bob |
| --- | --- | --- |
| secret | a = 6 | b = 15 |
| send | A = 5⁶ mod 23 = **8** | B = 5¹⁵ mod 23 = **19** |
| compute | B⁶ mod 23 = **2** | A¹⁵ mod 23 = **2** |

Both reach 2 because (g^b)^a = g^(ab) = (g^a)^b. The eavesdropper sees p, g, 8 and 19. To find 2 she needs a (from 8 = 5^a) or b.

## The discrete logarithm problem

Given p, g and A = g^a mod p, find a. Raising to a power is fast (square and multiply). Going backwards has no known fast classical method for well-chosen large p. For tiny p you just try every a. [Lab 19](/labs/lab19-diffie-hellman.html) does this, and also baby-step giant-step, which needs about √p steps instead of p. For p = 1,000,003 that is 1,766 steps versus 765,432, from the same hidden exponent. Neither approach is useful for real sizes, which is the point of choosing large parameters.

## What DH does not give you

Unauthenticated Diffie-Hellman has no idea who it is talking to. A man in the middle runs one exchange with Alice and another with Bob, and relays. [Lab 19](/labs/lab19-diffie-hellman.html) shows both keys. Real protocols add authentication with signatures or certificates, which is why the signature algorithms of module 11 matter as much as the key exchange.

## Educational, not standardized

The lab uses tiny numbers and no authentication. Deployed key exchange uses standardized groups or curves, validated libraries and authenticated handshakes.
