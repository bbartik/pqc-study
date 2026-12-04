"""Lab 8: Brute-force recovery of an intentionally weak LWE secret.

EDUCATIONAL ONLY. Standard library only. This attacks a toy with n = 2.

Learning objectives
  * Recover s by trying every candidate and checking that b - s'A is small.
  * Count how the search space grows as q^n.
  * Understand that this works only because n and q are tiny.

Mathematical background
  For each candidate s', compute the residual b - s'A mod q. If s' is right, every
  entry is a small error. Wrong candidates give residuals that look random, so with
  enough equations only the true s (or a very few look-alikes) pass the test.
  Cost is q^n candidates. Real parameters use n * 256 coordinates with q = 3329, so
  the space is astronomically large, and smarter lattice attacks (BKZ with sieving)
  set the real security level.

Expected output
  search space: q^n = 32^2 = 1024 candidates
  candidates with all |residual| <= 2: [[3, 5], [23, 19]]
  true secret [3, 5] found: True
  exact-match search (no noise allowed) finds: [] -> the noise breaks exact solving
  n=2, q=32 -> 1,024 tries. n=20, q=32 -> 32^20 = 1.27e+30 tries.

Exercises
  1. Lower the bound to 1. What happens to the number of candidates?
  2. Add a fourth column to A. How does the number of survivors change?
  3. Estimate the work for n = 20 at q = 32. Is it feasible?
"""
from itertools import product

from lwe_edu import DEFAULT_A, DEFAULT_E, DEFAULT_Q, DEFAULT_S, centered, keygen, vec_times_mat


def brute_force(A, b, q, bound):
    """Return all candidates s' whose residual entries are all within +/- bound."""
    n = len(A)
    hits = []
    for cand in product(range(q), repeat=n):
        sA = vec_times_mat(list(cand), A)
        if all(abs(centered(b[j] - sA[j], q)) <= bound for j in range(len(b))):
            hits.append(list(cand))
    return hits


def main() -> None:
    A, s, e, q = DEFAULT_A, DEFAULT_S, DEFAULT_E, DEFAULT_Q
    b = keygen(A, s, e, q)
    print(f"search space: q^n = {q}^{len(A)} = {q ** len(A)} candidates")
    hits = brute_force(A, b, q, bound=2)
    print("candidates with all |residual| <= 2:", hits)
    print("true secret", s, "found:", s in hits)
    exact = brute_force(A, b, q, bound=0)
    print("exact-match search (no noise allowed) finds:", exact, "-> the noise breaks exact solving")
    print("n=2, q=32 -> 1,024 tries. n=20, q=32 -> 32^20 =", f"{32 ** 20:.2e}", "tries.")


if __name__ == "__main__":
    main()
