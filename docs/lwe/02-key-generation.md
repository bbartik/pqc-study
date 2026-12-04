# Key generation

> **Educational and insecure.** Regev-style toy, not ML-KEM. *Related lab: [Lab 4](/labs/lab04-lwe-keygen.html).*

Alice has A, s, e and q from the setup table. She computes the public key b = (sA + e) mod q.

## Step 1: compute sA

s = [3, 5] is 1 × 2 and A is 2 × 3, so sA is 1 × 3. Each entry is a dot product of s with a column of A.

- Column 1 of A is [2, 4]: 3×2 + 5×4 = 6 + 20 = **26**
- Column 2 of A is [1, 3]: 3×1 + 5×3 = 3 + 15 = **18**
- Column 3 of A is [5, 2]: 3×5 + 5×2 = 15 + 10 = **25**

sA = [26, 18, 25].

## Step 2: add the error

e = [1, −1, 2].

- 26 + 1 = 27
- 18 + (−1) = 17
- 25 + 2 = 27

sA + e = [27, 17, 27].

## Step 3: reduce mod 32

All three values are already between 0 and 31, so nothing changes.

**b = [27, 17, 27].**

## What Alice does next

She publishes A and b. She keeps s secret. She can discard e.

## Why the error makes recovering s hard

Without e, the public key would be sA = [26, 18, 25]. An attacker takes two equations and solves for s by Gaussian elimination, exactly as in [linear systems](/math/04-linear-systems.html). That recovers [3, 5] in a few lines.

With e, each of the three published numbers is off by a small unknown amount. Run the same elimination on the published b using columns 2 and 3 (values 17 and 27) and you get [11, 2] instead of [3, 5], and nothing says the answer is wrong (lab 3). Other choices of equations give other wrong answers.

Here is the catch for the attacker. Each entry of the error is only −2, −1, 0, 1 or 2, small enough that guessing seems possible, but there are three entries, and the secret has two entries that each could be any of 32 values. Real schemes use hundreds of entries in each, so the attacker must search a space that grows exponentially, or solve a hard closest-point problem on a lattice ([lattices](/math/07-lattices.html)). Lab 8 brute-forces this toy and shows why the same method cannot scale: 32² = 1,024 tries here, but 32²⁰ ≈ 1.3 × 10³⁰ at just dimension 20.

Even in this toy, brute force finds a **second** candidate, [23, 19], that also fits within |error| ≤ 2. With tiny numbers there are several plausible answers, which is itself a sign that this toy is not secure.
