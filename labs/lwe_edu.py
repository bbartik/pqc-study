"""Educational Regev-style LWE helpers shared by labs 4 to 8.

EDUCATIONAL AND INSECURE. The dimensions are tiny, the modulus is tiny and the
randomness is chosen by the caller. This is NOT ML-KEM and must never protect
real data.

Convention: ROW vectors. A secret s is a list of n integers, A is an n x m matrix
(n rows, m columns), so s*A is a row vector of length m.

    public key   b = (s*A + e)  mod q
    encrypt      u = (A*r)      mod q          (r is a column vector of length m)
                 v = (b.r + m*q/2) mod q       (b.r is a dot product)
    decrypt      d = (v - s.u)  mod q, then round to the nearer of 0 and q/2
"""

Matrix = list  # list of rows, each a list of ints
Vector = list

DEFAULT_A = [[2, 1, 5], [4, 3, 2]]
DEFAULT_S = [3, 5]
DEFAULT_E = [1, -1, 2]
DEFAULT_Q = 32
DEFAULT_R = [1, 0, 1]
DEFAULT_M = 1


def dot(a: Vector, b: Vector) -> int:
    """Plain integer dot product (no reduction)."""
    if len(a) != len(b):
        raise ValueError(f"dot: length mismatch {len(a)} vs {len(b)}")
    return sum(x * y for x, y in zip(a, b))


def vec_times_mat(v: Vector, A: Matrix) -> Vector:
    """Row vector times matrix: (1 x n) * (n x m) -> (1 x m), no reduction."""
    n = len(A)
    if len(v) != n:
        raise ValueError(f"vector length {len(v)} does not match matrix rows {n}")
    m = len(A[0])
    return [sum(v[i] * A[i][j] for i in range(n)) for j in range(m)]


def mat_times_vec(A: Matrix, r: Vector) -> Vector:
    """Matrix times column vector: (n x m) * (m x 1) -> (n x 1), no reduction."""
    m = len(A[0])
    if len(r) != m:
        raise ValueError(f"vector length {len(r)} does not match matrix columns {m}")
    return [sum(A[i][j] * r[j] for j in range(m)) for i in range(len(A))]


def centered(x: int, q: int) -> int:
    """Representative of x mod q in the range -q/2 < x <= q/2."""
    x %= q
    return x - q if x > q // 2 else x


def circ_dist(x: int, y: int, q: int) -> int:
    """Distance between x and y going around a circle of circumference q."""
    d = (x - y) % q
    return min(d, q - d)


def keygen(A: Matrix, s: Vector, e: Vector, q: int) -> Vector:
    """b = (s*A + e) mod q."""
    sA = vec_times_mat(s, A)
    if len(e) != len(sA):
        raise ValueError("error vector must have one entry per column of A")
    return [(sA[j] + e[j]) % q for j in range(len(sA))]


def encrypt(A: Matrix, b: Vector, r: Vector, m: int, q: int):
    """Return (u, v). u = A*r mod q, v = (b.r + m*q/2) mod q."""
    if q % 2:
        raise ValueError("this binary encoding needs an even modulus")
    u = [x % q for x in mat_times_vec(A, r)]
    v = (dot(b, r) + m * (q // 2)) % q
    return u, v


def decode_bit(d: int, q: int) -> int:
    """Round d to the nearer of 0 and q/2. Ties go to 0 by convention here."""
    return 1 if circ_dist(d, q // 2, q) < circ_dist(d, 0, q) else 0


def decrypt(s: Vector, u: Vector, v: int, q: int):
    """Return (d, bit) where d = (v - s.u) mod q."""
    d = (v - dot(s, u)) % q
    return d, decode_bit(d, q)


def residual_noise(e: Vector, r: Vector, q: int) -> int:
    """The error term left in d after cancellation: e.r reduced to (-q/2, q/2]."""
    return centered(dot(e, r), q)


def max_safe_noise(q: int) -> int:
    """Largest |noise| that still decodes correctly: strictly below q/4."""
    return (q - 1) // 4 if q % 4 else q // 4 - 1


def trace(A, s, e, q, r, m) -> dict:
    """Every intermediate value of keygen, encrypt and decrypt, for printing."""
    sA = vec_times_mat(s, A)
    b = [(sA[j] + e[j]) % q for j in range(len(sA))]
    Ar = mat_times_vec(A, r)
    u = [x % q for x in Ar]
    br = dot(b, r)
    v = (br + m * (q // 2)) % q
    su = dot(s, u)
    d = (v - su) % q
    return dict(sA=sA, b=b, Ar=Ar, u=u, br=br, v=v, su=su, d=d,
                noise=residual_noise(e, r, q), bit=decode_bit(d, q))
