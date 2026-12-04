# Fiat-Shamir with aborts

> **Educational simplification.** The scalar example below is for intuition only. [Lab 14](/labs/lab14-toy-lattice-signature.html) builds a toy that mirrors ML-DSA's mechanics. It is not ML-DSA and is not secure.

ML-DSA and its ancestor Dilithium follow one pattern: turn an interactive proof of knowledge into a signature, and repair the one place where the proof would leak the key.

## Step 1: an interactive proof

Alice has a secret s and publishes t = A s + e (a Module-LWE-style key). To prove she knows a short s without revealing it:

1. **Commit.** Alice picks a random mask y and sends w = A y.
2. **Challenge.** Bob sends a small random c.
3. **Respond.** Alice sends z = y + c·s.
4. **Check.** Bob computes A z − c·t = A y + c·A s − c·(A s + e) = w − c·e. That is w up to the small term c·e, so Bob accepts if it is close to w and z is short.

## Step 2: make it a signature (Fiat-Shamir)

Remove Bob. Let a hash of the commitment and the message play the challenge: c = Hash(w, message). Now Alice can produce (c, z) alone, and anyone can run the check. The hash is why the challenge cannot be chosen after the fact.

## A tiny scalar example

Take q = 97 and single numbers instead of vectors: A = 45, secret s = 3, error e = −1.

- Public key: t = 45·3 − 1 = 134 mod 97 = 37.
- Mask y = 20, so w = 45·20 mod 97 = 900 mod 97 = 27.
- Challenge c = 1. Response z = y + c·s = 23.
- Verifier: A·z − c·t = 1035 − 37 = 998 mod 97 = 28.

The verifier gets 28, not 27. The gap is c·e = −1. The verifier cannot recompute w exactly, so the scheme hashes only the **high bits** of w. With "high bits = divide by 10", both 27 and 28 give 2, the hashes match and the signature verifies. This is the job of HighBits in ML-DSA.

It breaks if the gap pushes the value across a rounding boundary. If w were 29, w − c·e would be 30 and the high bits would change from 2 to 3. So the signer must check, before releasing a signature, that the low bits of w − c·e stay a safe distance from a boundary. That is the second rejection check.

## Step 3: why z must not leak s

The response z = y + c·s is the mask plus a multiple of the secret. If y is not much larger than c·s, then z reveals c·s. Collect many signatures and statistics reveal s itself.

[Lab 14](/labs/lab14-toy-lattice-signature.html) shows it. With a mask of size 30 and no rejection, averaging c̄·z over 5,000 signatures recovers all 16 coefficients of s exactly (c̄ is c with x replaced by x⁻¹, so the average of c̄·c tends to the number of nonzero entries of c). With a mask of size 100,000 the same attack needs on the order of 10^10 signatures or more, but the leak is still there. Making the mask larger only slows the attack. It does not remove it.

## Step 4: rejection sampling removes the dependence

The fix is to **abort and retry**. Let β bound the size of c·s. The signer accepts z only if every coefficient satisfies |z_i| < γ₁ − β, where γ₁ is the mask range.

For a fixed value of c·s, every mask y that keeps z inside that window is equally likely, because each coefficient of y has the same probability of landing on any value. So the *accepted* z is uniformly distributed over the window and does not depend on s. A signature reveals nothing about s beyond what the public key already does. The price is that some attempts are thrown away.

The expected number of attempts follows from the acceptance probabilities. Per coefficient, a mask in [−γ₁+1, γ₁] is accepted with probability (2(γ₁ − β) − 1) / (2γ₁). Over the l·n coefficients of z, and a similar estimate for the k·n low-bits coefficients, [Lab 14](/labs/lab14-toy-lattice-signature.html) predicts:

| Setting | Predicted attempts | Measured or stated |
| --- | --- | --- |
| Toy (n = 16, k = l = 2) | 1.01 | 1.00 |
| Toy with a deliberately tight mask (γ₁ = 250) | 3.96 | 3.98 |
| ML-DSA-44 sizes (n = 256, k = l = 4, β = 78) | 4.30 | 4.25 (FIPS 204) |

The toy almost never rejects because it is small. At real sizes, roughly three of every four attempts are discarded for ML-DSA-44. That is by design, not a defect.

## Sequence

```seq
participants: Signer | Verifier
Signer: Sample mask y. Compute w = A y and keep the high bits w1.
Signer: Challenge c = Hash(message, w1). c is sparse, with tau entries of +1 or -1.
Signer: Response z = y + c s1. Check |z| and the low bits of w - c s2. If either is too large, discard and start again with a new y.
Signer -> Verifier: message and signature (c, z)
Verifier: Recompute w' = A z - c t. This equals w - c s2, so its high bits equal w1.
Verifier: Accept if Hash(message, high bits of w') = c and |z| is below the bound.
```

## Where this differs from FIPS 204

The lab leaves out public-key compression and hints, the NTT, exact sampling and encodings, hedged randomness and everything needed for side-channel resistance. The [next chapter](/sigs/03-ml-dsa.html) puts those back.

## Check yourself

1. In the scalar example, what would happen to verification if the high-bits boundary fell between 27 and 28?
2. Why does accepting only |z| < γ₁ − β make z independent of s?
3. Why is it fine that about three of four attempts are rejected at ML-DSA-44 sizes?

Answers: (1) the hashes would differ and a correct signature would fail, which is why the low-bits check exists; (2) for any c·s within the bound, all masks that stay in the window are equally likely; (3) rejection happens inside the signer before anything is released, so only the signing time varies, not the security.
