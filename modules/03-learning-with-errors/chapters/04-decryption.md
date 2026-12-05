# Decryption and the algebra of cancellation

> **Educational and insecure.** Regev-style toy, not ML-KEM. *Related lab: [Lab 6](/labs/lab06-lwe-decrypt.html).*

Alice receives (u, v) = ([7, 6], 6). She knows s = [3, 5].

## Step 1: compute s·u

s·u = 3×7 + 5×6 = 21 + 30 = **51**.

## Step 2: compute d = (v − s·u) mod q

v − s·u = 6 − 51 = −45.

−45 mod 32: add 64, giving **19**.

d = 19.

## Step 3: round to recover the bit

Where is 19 on the circle of 32 points?

- Distance to 0: min(19, 32 − 19) = min(19, 13) = **13**
- Distance to 16: |19 − 16| = **3**

19 is closer to 16, so the decoded bit is **1**. This matches Bob's m.

Check with m = 0: Bob would have sent v = (54 + 0) mod 32 = 22. Then d = (22 − 51) mod 32 = (−29) mod 32 = 3, whose distance to 0 is 3 and to 16 is 13, decoded as 0.

## Why it works: the algebra

Start with what Bob computed for v, before reducing:

v = b·r + m·q/2

and b = sA + e, so

v = (sA + e)·r + m·q/2 = (sA)·r + e·r + m·q/2.

What Alice computed from u = Ar:

s·u = s·(Ar) = (sA)·r.

The associative law: multiplying s by (A r) gives the same thing as multiplying (s A) by r. Now subtract:

v − s·u = (sA)·r + e·r + m·q/2 − (sA)·r = **m·q/2 + e·r**.

The term (sA)·r depends on the secret and cancels exactly. Alice cancels the secret term without knowing r, because both v and u already contain r.

Check the numbers. sA = [26, 18, 25] and r = [1, 0, 1], so (sA)·r = 26 + 25 = 51, matching s·u = 51. The leftover: e·r = 1×1 + (−1)×0 + 2×1 = **3**, so d = 16 + 3 = 19. ✓.

## Why Alice does not need r or the error

- She never computes e·r. It is just the small leftover that she lets rounding wipe out.
- She never needs r: its effect is already folded into u.
- She does not need to remember e. It only mattered during key generation.

## Residual error and rounding

The decrypted value is not exactly 0 or 16. It is within a small distance of the right position, off by the **residual error** e·r (here 3). Rounding to the nearest position removes that small error, as long as it is smaller than **q/4 = 8**. That is the next chapter's subject.
