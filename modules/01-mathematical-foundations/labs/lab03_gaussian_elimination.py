"""Lab 3: Linear systems and Gaussian elimination, with and without errors.

EDUCATIONAL ONLY. Standard library only.

Learning objectives
  * Solve a linear system by Gaussian elimination.
  * Do it modulo q, where "division" is multiplication by an inverse.
  * See that exact equations leak the secret and noisy equations do not.

Mathematical background
  Row operations (swap, scale, add a multiple of one row to another) never change
  the solution of a linear system. Reduce to the identity and read off the answer.
  Modulo q you can only divide by numbers that have an inverse, so pivots must be
  coprime to q. Here q = 32, so pivots must be odd. With the worked example the
  equations from columns 2 and 3 of A are  s*[[1,5],[3,2]] = (b2, b3).
  If b is exact, elimination returns s. If b has errors, elimination returns a
  different, wrong vector and you cannot tell it is wrong. This is why LWE adds e.

Expected output
  exact sA       = [26, 18, 25]
  noisy b        = [27, 17, 27]
  system from columns 2 and 3 of A: [[1, 5], [3, 2]]
  solve with exact values -> [3, 5] (true s = [3, 5])
  solve with noisy values -> [11, 2] (wrong, and nothing says so)
  columns 1 and 2 of A (even pivot) -> None

Exercises
  1. Change q to 31 (prime). Does every nonzero pivot work now?
  2. Pick columns 1 and 2 of A. Why does elimination fail mod 32?
  3. With 3 noisy equations and 2 unknowns, how could you notice the noise?
"""
from math import gcd


def solve_mod(M, rhs, q):
    """Solve x*M = rhs (row-vector convention) mod q for square M. Returns x or None."""
    n = len(M)
    # x*M = rhs  <=>  M^T x^T = rhs^T : augment the transposed system
    rows = [[M[j][i] % q for j in range(n)] + [rhs[i] % q] for i in range(n)]
    for col in range(n):
        piv = next((r for r in range(col, n) if gcd(rows[r][col], q) == 1), None)
        if piv is None:
            return None
        rows[col], rows[piv] = rows[piv], rows[col]
        inv = pow(rows[col][col], -1, q)
        rows[col] = [(x * inv) % q for x in rows[col]]
        for r in range(n):
            if r != col and rows[r][col]:
                f = rows[r][col]
                rows[r] = [(a - f * b) % q for a, b in zip(rows[r], rows[col])]
    return [rows[i][n] for i in range(n)]


def main() -> None:
    q = 32
    A = [[2, 1, 5], [4, 3, 2]]
    s = [3, 5]
    e = [1, -1, 2]
    exact = [(s[0] * A[0][j] + s[1] * A[1][j]) % q for j in range(3)]
    noisy = [(exact[j] + e[j]) % q for j in range(3)]
    print("exact sA       =", exact)
    print("noisy b        =", noisy)
    cols = [1, 2]
    M = [[A[i][j] for j in cols] for i in range(2)]
    print("system from columns 2 and 3 of A:", M)
    print("solve with exact values ->", solve_mod(M, [exact[j] for j in cols], q), "(true s = [3, 5])")
    print("solve with noisy values ->", solve_mod(M, [noisy[j] for j in cols], q), "(wrong, and nothing says so)")
    print("columns 1 and 2 of A (even pivot) ->", solve_mod([[2, 1], [4, 3]], [exact[0], exact[1]], q))


if __name__ == "__main__":
    main()
