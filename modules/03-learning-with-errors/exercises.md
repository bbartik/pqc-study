# Exercises: Learning With Errors

Taken from the lab docstrings, so each exercise names the lab and code you change. Attempt each before reading the chapters' answers.

## Lab 4: LWE key generation

1. Change e to [0, 0, 0]. Confirm b equals sA.
2. Pick another s and recompute b by hand, then check.
3. How many different s could produce a given b if the errors are allowed to be
   any of -2..2 in each of 3 positions? (Hint: lab 8.)

## Lab 5: LWE encryption

1. Encrypt m = 0 with the same r. Which part of the output changes?
2. Use r = [0, 1, 1]. Recompute u and v by hand.
3. If Bob reuses r for two messages, what does an eavesdropper learn from v1 - v2?

## Lab 6: LWE decryption and the algebra of cancellation

1. Change e to [3, 3, 3]. At what r does decryption first fail?
2. Verify d - m*q/2 equals e.r (mod q) for five random r vectors.
3. Why is a larger q not enough by itself to make LWE secure?

## Lab 7: Noise budget and decryption failures

1. Choose e so that exactly half of the r vectors fail.
2. For q = 64, what is the largest safe |e.r|?
3. Real ML-KEM-768 fails with probability about 2^-164.8. Why is "never" a fair summary?

## Lab 8: Brute-force recovery of an intentionally weak LWE secret

1. Lower the bound to 1. What happens to the number of candidates?
2. Add a fourth column to A. How does the number of survivors change?
3. Estimate the work for n = 20 at q = 32. Is it feasible?

## Lab 27: Learning Parity with Noise (LPN), and noise margins as in PAM4 signalling

1. Set TAU to 0.25. Predict (1 - tau)^n for n = 8 and check it against the lab's measurement.
2. Raise N to 14. How does the number of subset guesses grow, and what does that say about parameter size?
3. At what sigma does PAM4 reach the symbol error rate PAM2 has at sigma = 1? (Use ser_pam4.)
