# Linear systems and Gaussian elimination

*Related lab: [Lab 3, Gaussian elimination](/labs/lab03-gaussian-elimination.html).*

## A system of equations

Suppose we know the first two entries of sA for an unknown s = [s₁, s₂], using columns 2 and 3 of A:

- Column 2 of A is [1, 3]: 1·s₁ + 3·s₂ = 18
- Column 3 of A is [5, 2]: 5·s₁ + 2·s₂ = 25

Two equations, two unknowns. This is a **linear system**.

## Gaussian elimination

The method: use **row operations** that never change the answer, to simplify the system until it spells out the solution.

Allowed operations:

1. Swap two equations.
2. Multiply an equation by a nonzero number.
3. Add a multiple of one equation to another.

Strategy: use the first equation to eliminate s₁ from the second, then solve for s₂, then back-substitute.

## Over ordinary numbers

From 1·s₁ + 3·s₂ = 18 and 5·s₁ + 2·s₂ = 25:

1. Multiply the first equation by 5: 5·s₁ + 15·s₂ = 90.
2. Subtract the second: (5s₁ + 15s₂) − (5s₁ + 2s₂) = 90 − 25, so 13·s₂ = 65 and s₂ = 5.
3. Back-substitute: s₁ + 3·5 = 18, so s₁ = 3.

The secret [3, 5] has been recovered in a few lines.

## Modulo q

The same steps work mod q = 32, with one change: "divide" means "multiply by the inverse". You can only divide by numbers coprime to q. Here every pivot used must be odd.

Step by step mod 32, with the exact values [18, 25]:

1. The pivot in the first equation is 1 (inverse 1), so s₁ + 3·s₂ ≡ 18.
2. To eliminate s₁ from the second equation, subtract 5 times the first: (2 − 15)·s₂ ≡ 25 − 90, that is −13·s₂ ≡ −65 (mod 32).
3. −13 ≡ 19 and −65 ≡ 31 (mod 32), so 19·s₂ ≡ 31.
4. The inverse of 19 mod 32 is 27 (since 19 × 27 = 513 = 16×32 + 1), so s₂ ≡ 31 × 27 = 837 ≡ 5 (mod 32).
5. s₁ ≡ 18 − 3·5 = 3.

Same answer: [3, 5].

## What happens with errors

Now use the published values b = [27, 17, 27]. Columns 2 and 3 give 17 and 27, not 18 and 25. Running the same elimination on the noisy values returns [11, 2], which is wrong, and nothing in the process says it is wrong (see lab 3).

This is the whole security idea of LWE:

- **Without errors:** a handful of equations give the secret. Elimination is fast, even for huge systems.
- **With small errors:** every equation is slightly wrong. A different set of equations gives a different wrong answer, and there is no cheap way to tell which choices are close to right. Finding the true secret becomes a hard "closest point" problem.

Elimination is efficient, but it assumes the equations are exact. Noise breaks that assumption.
