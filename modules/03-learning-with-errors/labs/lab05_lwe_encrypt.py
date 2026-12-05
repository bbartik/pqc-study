"""Lab 5: LWE encryption.

EDUCATIONAL AND INSECURE (Regev-style toy, not ML-KEM). Standard library only.

Learning objectives
  * Compute u = Ar mod q and v = (b.r + m*q/2) mod q.
  * Explain why both pieces use the same random vector r.
  * List what Bob generates, knows, sends and keeps.

Mathematical background
  Bob has the public A and b. He picks a random vector r with small entries,
  here r = [1, 0, 1] as a column. u = A r hides r behind the matrix. v = b.r adds
  up the b entries that r selects, then adds m*q/2 so a 1 bit sits half way around
  the circle from a 0 bit. Using the SAME r in both is what lets Alice cancel the
  secret later (lab 6). Bob never learns s, and Alice never learns r.

Expected output
  Bob knows A = [[2, 1, 5], [4, 3, 2]] and b = [27, 17, 27]
  Bob picks r = [1, 0, 1] and message bit m = 1
  A r        = [7, 6] -> u = A r mod 32 = [7, 6]
  b . r      = 27 + 0 + 27 = 54
  m * q/2    = 1 * 16 = 16
  v = (54 + 16) mod 32 = 6
  Bob sends (u, v). He keeps r and m. He never knew s or e.

Exercises
  1. Encrypt m = 0 with the same r. Which part of the output changes?
  2. Use r = [0, 1, 1]. Recompute u and v by hand.
  3. If Bob reuses r for two messages, what does an eavesdropper learn from v1 - v2?
"""
from lwe_edu import (DEFAULT_A, DEFAULT_E, DEFAULT_M, DEFAULT_Q, DEFAULT_R, DEFAULT_S,
                     dot, keygen, mat_times_vec)


def main() -> None:
    A, s, e, q, r, m = DEFAULT_A, DEFAULT_S, DEFAULT_E, DEFAULT_Q, DEFAULT_R, DEFAULT_M
    b = keygen(A, s, e, q)
    print("Bob knows A =", A, "and b =", b)
    print("Bob picks r =", r, "and message bit m =", m)
    Ar = mat_times_vec(A, r)
    print("A r        =", Ar, "-> u = A r mod", q, "=", [x % q for x in Ar])
    br = dot(b, r)
    print(f"b . r      = {' + '.join(str(b[j]*r[j]) for j in range(3))} = {br}")
    print(f"m * q/2    = {m} * {q//2} = {m*(q//2)}")
    print(f"v = ({br} + {m*(q//2)}) mod {q} =", (br + m * (q // 2)) % q)
    print("Bob sends (u, v). He keeps r and m. He never knew s or e.")


if __name__ == "__main__":
    main()
