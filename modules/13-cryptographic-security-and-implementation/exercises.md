# Exercises: Cryptographic Security and Implementation

Taken from the lab docstrings, so each exercise names the lab and code you change. Attempt each before reading the chapters' answers.

## Lab 23: Lattice reduction (LLL) from scratch, and an attack on toy LWE

1. Run lll on a 2-dimensional basis of your own. How does the reduced basis compare with the original?
2. Add 12 and 24 to NOISE_BOUNDS. At what bound does the attack stop working at this size?
3. Try n = 4, 6 and 8 with m = 14 and bounds 2, 4, 8. What trend do you see, and why (the lattice's
   shortest vector gets shorter as n grows while the noise stays the same)?

## Lab 24: A timing side channel, simulated, and the constant-time fix

1. Make the secret 16 bytes long. How many oracle queries does the attack need, and how many would blind guessing need?
2. recover_secret keeps the candidate with the most steps. If the oracle added random noise of plus or minus
   one step, how would you adapt the attack? (Hint: repeat each query and average.)
3. Why does a constant step count not by itself guarantee constant time on real hardware (think of caches and branch prediction)?

## Lab 25: Known-answer tests against NIST ACVP vectors, and ML-KEM input validation

1. Flip one bit in a ciphertext from the decapsulation vectors. Does decaps_internal raise an error? What does it return, and why?
2. Change one coefficient of an encapsulation key to 3329 or larger. Which check rejects it?
3. Pick a failing key-check vector and explain from its 'reason' field which rule it breaks.
