# Exercises: Classical Cryptography

Taken from the lab docstrings, so each exercise names the lab and code you change. Attempt each before reading the chapters' answers.

## Lab 19: Diffie-Hellman key exchange and the discrete logarithm, on toy numbers

1. Change a and b. Check that both sides still agree.
2. Use p = 1009 and a generator found by find_generator. How many steps does brute force take on average?
3. Run the exchange with an active attacker who replaces A and B with her own values. Who shares a key with whom?

## Lab 20: Textbook RSA on toy numbers, and why it is not RSA as deployed

1. Pick p = 101, q = 113 and e = 3 (check gcd(e, phi) = 1). Compute d, encrypt 42 and decrypt it.
2. Use trial_division on a product of two 7-digit primes. How many divisions does it take?
3. Why does malleability matter for a protocol that decrypts a session key sent by a client?

## Lab 21: A toy elliptic curve group, ECDH and its discrete logarithm

1. Compute 7*G by hand with the chord and tangent rules and check it against scalar_mult.
2. Change a to 3. Is the curve still non-singular? (Check 4a^3 + 27b^2 != 0 mod p.)
3. What goes wrong if you add a point to its own negative, and how does the code handle it?

## Lab 22: Order finding, the part of Shor's algorithm a quantum computer speeds up

1. Factor N = 21 with a = 2. What is the order? Does the method work for every a?
2. For N = 21 find an a whose order is odd, and say why the method fails there.
3. How many steps does order() take as N grows? Time N = 10007 * 10009.
