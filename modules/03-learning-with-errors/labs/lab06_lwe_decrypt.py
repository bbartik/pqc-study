"""Lab 6: LWE decryption and the algebra of cancellation.

EDUCATIONAL AND INSECURE (Regev-style toy, not ML-KEM). Standard library only.

Learning objectives
  * Compute d = (v - s.u) mod q and round it to recover m.
  * Show that d = m*q/2 + e.r, so only the small residual error remains.
  * Explain why Alice needs neither r nor e.

Mathematical background
  v   = b.r + m*q/2        = (sA + e).r + m*q/2
  s.u = s.(A r)            = (sA).r
  v - s.u = (sA).r + e.r + m*q/2 - (sA).r = m*q/2 + e.r
  The secret-dependent term (sA).r cancels exactly because u and v both used r.
  What is left is the residual error e.r. If |e.r| < q/4 the value sits closer to
  m*q/2 than to the other bit's position, so rounding recovers m.

Expected output
  Alice receives u = [7, 6]  v = 6
  s . u      = 3*7 + 5*6 = 51
  d = (v - s.u) mod 32 = (6 - 51) mod 32 = 19
  residual error e.r = 1*1 + -1*0 + 2*1 = 3  (Alice cannot compute this)
  expected d = m*q/2 + e.r = 16 + 3 = 19
  distance to 0 = 13, distance to q/2 = 3
  decoded bit = 1 (original m = 1 )
  centered d - q/2 = 3

Exercises
  1. Change e to [3, 3, 3]. At what r does decryption first fail?
  2. Verify d - m*q/2 equals e.r (mod q) for five random r vectors.
  3. Why is a larger q not enough by itself to make LWE secure?
"""
from lwe_edu import (DEFAULT_A, DEFAULT_E, DEFAULT_M, DEFAULT_Q, DEFAULT_R, DEFAULT_S,
                     centered, decode_bit, dot, encrypt, keygen)


def main() -> None:
    A, s, e, q, r, m = DEFAULT_A, DEFAULT_S, DEFAULT_E, DEFAULT_Q, DEFAULT_R, DEFAULT_M
    b = keygen(A, s, e, q)
    u, v = encrypt(A, b, r, m, q)
    print("Alice receives u =", u, " v =", v)
    su = dot(s, u)
    print(f"s . u      = {s[0]}*{u[0]} + {s[1]}*{u[1]} = {su}")
    d = (v - su) % q
    print(f"d = (v - s.u) mod {q} = ({v} - {su}) mod {q} = {d}")
    er = dot(e, r)
    print(f"residual error e.r = {e[0]}*{r[0]} + {e[1]}*{r[1]} + {e[2]}*{r[2]} = {er}  (Alice cannot compute this)")
    print(f"expected d = m*q/2 + e.r = {m*(q//2)} + {er} = {(m*(q//2)+er) % q}")
    print(f"distance to 0 = {min(d, q-d)}, distance to q/2 = {abs(d-q//2)}")
    print("decoded bit =", decode_bit(d, q), "(original m =", m, ")")
    print("centered d - q/2 =", centered(d - q // 2, q))


if __name__ == "__main__":
    main()
