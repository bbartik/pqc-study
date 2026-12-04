"""Lab 4: LWE key generation.

EDUCATIONAL AND INSECURE (Regev-style toy, not ML-KEM). Standard library only.

Learning objectives
  * Compute the public key b = (sA + e) mod q step by step.
  * State what Alice keeps (s, e) and what she publishes (A, b).
  * See how the error turns exact equations into noisy ones.

Mathematical background
  Alice picks a public matrix A (2 x 3 here), a secret row vector s (length 2) and a
  small error row vector e (length 3). She publishes A and b = sA + e mod q.
  Without e, b = sA and Gaussian elimination (lab 3) recovers s.

Expected output
  A = [[2, 1, 5], [4, 3, 2]]  s = [3, 5]  e = [1, -1, 2]  q = 32
  column 1: s . [2, 4] = 3*2 + 5*4 = 26
  column 2: s . [1, 3] = 3*1 + 5*3 = 18
  column 3: s . [5, 2] = 3*5 + 5*2 = 25
  sA        = [26, 18, 25]
  sA + e    = [27, 17, 27]
  b = (sA+e) mod 32 = [27, 17, 27]
  Alice publishes A and b. She keeps s (and forgets e).

Exercises
  1. Change e to [0, 0, 0]. Confirm b equals sA.
  2. Pick another s and recompute b by hand, then check.
  3. How many different s could produce a given b if the errors are allowed to be
     any of -2..2 in each of 3 positions? (Hint: lab 8.)
"""
from lwe_edu import DEFAULT_A, DEFAULT_E, DEFAULT_Q, DEFAULT_S, keygen, vec_times_mat


def main() -> None:
    A, s, e, q = DEFAULT_A, DEFAULT_S, DEFAULT_E, DEFAULT_Q
    print("A =", A, " s =", s, " e =", e, " q =", q)
    sA = vec_times_mat(s, A)
    for j in range(3):
        col = [A[i][j] for i in range(2)]
        print(f"column {j+1}: s . {col} = {s[0]}*{col[0]} + {s[1]}*{col[1]} = {sA[j]}")
    print("sA        =", sA)
    print("sA + e    =", [sA[j] + e[j] for j in range(3)])
    print("b = (sA+e) mod", q, "=", keygen(A, s, e, q))
    print("Alice publishes A and b. She keeps s (and forgets e).")


if __name__ == "__main__":
    main()
