"""Lab 14: A toy lattice signature with rejection sampling (ML-DSA mechanics, simplified).

EDUCATIONAL ONLY. NOT ML-DSA. NOT FOR PRODUCTION. Standard library only.

Learning objectives
  * Walk through Fiat-Shamir with aborts: commit w = A y, challenge c, response z = y + c s1.
  * See why the verifier can recompute the commitment from the public key alone.
  * Watch rejection sampling at work and count the loop iterations.
  * See what leaks if the mask y is too small and nothing is rejected.

Mathematical background
  Ring R_q = Z_q[x]/(x^16 + 1) with q = 8,380,417 (the ML-DSA modulus). Real ML-DSA uses
  n = 256. A is a k x l matrix of ring elements; the secret is (s1, s2) with coefficients in
  [-eta, eta]; the public key is t = A s1 + s2.
  Sign: pick a wide random mask y, compute w = A y, keep only its high bits w1, hash
  (message, w1) to a sparse challenge c with tau coefficients of +-1, and answer
  z = y + c s1. Reject and retry if z is large (it would leak s1) or if the low bits of
  w - c s2 are close to a rounding boundary (the verifier could not recover w1).
  Verify: A z - c t = A y - c s2 = w - c s2. If the low-bits check passed, that has the
  same high bits as w, so hashing it reproduces the challenge.
  Left out compared with FIPS 204: the NTT, Power2Round and the hint vector (so the public
  key here is the full t), the 'tr' and context handling, the exact ExpandMask and sampling
  encodings, bit packing, hedged randomness and every constant-time measure.
  Parameters here: n = 16, k = l = 2, eta = 2, tau = 5, beta = tau * eta = 10,
  gamma1 = 2^17, gamma2 = (q - 1) / 88. The last four come from ML-DSA-44.

Expected output
  ring R_q = Z_q[x]/(x^16 + 1), q = 8380417, k = 2, l = 2
  beta = tau * eta = 10; accept only if |z| < 131062 and |low bits| < 95222
  signed after 1 attempt(s); max |z| = 129051
  verify(original message): True
  verify(altered message): False
  verify(z tampered by +1): False
  average attempts over 60 signatures: 1.00 (predicted 1.01; the toy is too small to reject often)
  tight mask gamma1 = 250: average 3.98, predicted 3.96
  ML-DSA-44 sizes (n=256, k=l=4, beta=78): predicted 4.30 loops; FIPS 204 states 4.25
  leak demo (gamma = 30, no rejection, 5000 signatures):
    secret   : [1, -2, -1, 0, 0, -2, 2, -2, 1, 2, -1, 0, 1, 1, 2, 0]
    recovered: [1, -2, -1, 0, 0, -2, 2, -2, 1, 2, -1, 0, 1, 1, 2, 0] match: True

Exercises
  1. Use predicted_attempts at ML-DSA-44 sizes (n=256, k=l=4) for beta = 78 and beta = 156.
     Which needs more loop iterations, and why?
  2. Call sign() with check_bounds=False and gamma1=250. What fraction of signatures does
     verify() accept?
  3. Run leak_demo with gamma = 100000 and 5000 signatures. Does recovery still work? Roughly
     how many signatures would it need?
"""
from hashlib import shake_128, shake_256

Q = 8380417
N = 16
K = 2
L = 2
ETA = 2
TAU = 5
BETA = TAU * ETA
GAMMA1 = 1 << 17
GAMMA2 = (Q - 1) // 88
ALPHA = 2 * GAMMA2


# ---------- deterministic sampling from SHAKE so the output is reproducible ----------
class Stream:
    def __init__(self, seed: bytes):
        self.x = shake_256(seed)
        self.pos = 0
        self.buf = b""

    def bytes(self, n):
        need = self.pos + n
        if need > len(self.buf):
            self.buf = self.x.digest(max(need * 2, 256))
        out = self.buf[self.pos:need]
        self.pos = need
        return out

    def below(self, bound):
        """Uniform integer in [0, bound) by rejection sampling on 3-byte chunks."""
        limit = (1 << 24) - ((1 << 24) % bound)
        while True:
            v = int.from_bytes(self.bytes(3), "little")
            if v < limit:
                return v % bound

    def poly(self, lo, hi):
        return [lo + self.below(hi - lo + 1) for _ in range(N)]


# ---------- ring arithmetic in Z_q[x]/(x^16 + 1), schoolbook ----------
def pmul(a, b):
    out = [0] * N
    for i, ai in enumerate(a):
        if ai == 0:
            continue
        for j, bj in enumerate(b):
            k = i + j
            if k < N:
                out[k] += ai * bj
            else:
                out[k - N] -= ai * bj
    return [c % Q for c in out]


def padd(a, b):
    return [(x + y) % Q for x, y in zip(a, b)]


def psub(a, b):
    return [(x - y) % Q for x, y in zip(a, b)]


def mat_vec(A, v):
    """k x l matrix of polys times a length-l vector of polys."""
    res = []
    for row in A:
        acc = [0] * N
        for aij, vj in zip(row, v):
            acc = padd(acc, pmul(aij, vj))
        res.append(acc)
    return res


def centered(x, m=Q):
    x %= m
    return x - m if x > m // 2 else x


# ---------- FIPS 204 helpers: Decompose, HighBits, LowBits ----------
def mod_pm(r, m):
    """r mod+- m: the representative of r in (-m/2, m/2]."""
    r %= m
    return r - m if r > m // 2 else r


def decompose(r):
    r = r % Q
    r0 = mod_pm(r, ALPHA)
    if r - r0 == Q - 1:
        return 0, r0 - 1
    return (r - r0) // ALPHA, r0


def high_bits(poly):
    return [decompose(c)[0] for c in poly]


def low_bits(poly):
    return [decompose(c)[1] for c in poly]


def inf_norm(poly):
    return max(abs(c) for c in poly)


def sample_in_ball(seed: bytes):
    """FIPS 204 Algorithm 29 shape: N coefficients, TAU of them +-1, rest 0."""
    s = shake_256(seed).digest(8 + 8192)  # n = 16 rejects most bytes, so draw plenty
    signs = int.from_bytes(s[:8], "little")
    pos = 8
    c = [0] * N
    for i in range(N - TAU, N):
        while True:
            j = s[pos]
            pos += 1
            if j <= i:
                break
        c[i] = c[j]
        c[j] = 1 - 2 * (signs & 1)
        signs >>= 1
    return c


def small_mul(c, s):
    """c * s with no modular reduction (both are small), centered integers."""
    return [centered(x) for x in pmul(c, s)]


# ---------- the scheme ----------
def expand_a(rho):
    st = Stream(b"A" + rho)
    return [[st.poly(0, Q - 1) for _ in range(L)] for _ in range(K)]


def keygen(seed: bytes):
    rho = shake_256(b"rho" + seed).digest(32)
    st = Stream(b"s" + seed)
    s1 = [st.poly(-ETA, ETA) for _ in range(L)]
    s2 = [st.poly(-ETA, ETA) for _ in range(K)]
    A = expand_a(rho)
    t = [padd(x, y) for x, y in zip(mat_vec(A, s1), s2)]
    return dict(rho=rho, t=t), dict(rho=rho, t=t, s1=s1, s2=s2, key=shake_256(b"K" + seed).digest(32))


def pack_w1(w1):
    return b"".join(bytes(x % 256 for x in poly) for poly in w1)


def message_hash(pk, msg: bytes):
    flat = b"".join(x.to_bytes(4, "little") for poly in pk["t"] for x in poly)
    return shake_256(pk["rho"] + flat + msg).digest(32)


def sign(sk, msg: bytes, check_bounds=True, gamma1=GAMMA1):
    """Return (c_tilde, z, attempts)."""
    pk = dict(rho=sk["rho"], t=sk["t"])
    A = expand_a(sk["rho"])
    mu = message_hash(pk, msg)
    attempt = 0
    while True:
        attempt += 1
        st = Stream(sk["key"] + mu + attempt.to_bytes(4, "little"))
        y = [st.poly(-gamma1 + 1, gamma1) for _ in range(L)]
        w = mat_vec(A, y)
        w1 = [high_bits(p) for p in w]
        c_tilde = shake_256(mu + pack_w1(w1)).digest(32)
        c = sample_in_ball(c_tilde)
        z = [[yc + zc for yc, zc in zip(yp, small_mul(c, sp))] for yp, sp in zip(y, sk["s1"])]
        cs2 = [small_mul(c, sp) for sp in sk["s2"]]
        r0 = [low_bits(psub(wp, [v % Q for v in cp])) for wp, cp in zip(w, cs2)]
        if check_bounds:
            if max(inf_norm(p) for p in z) >= gamma1 - BETA:
                continue
            if max(inf_norm(p) for p in r0) >= GAMMA2 - BETA:
                continue
        return c_tilde, z, attempt


def verify(pk, msg: bytes, sig, gamma1=GAMMA1):
    c_tilde, z = sig
    if max(inf_norm(p) for p in z) >= gamma1 - BETA:
        return False
    A = expand_a(pk["rho"])
    mu = message_hash(pk, msg)
    c = sample_in_ball(c_tilde)
    az = mat_vec(A, [[v % Q for v in p] for p in z])
    ct = [pmul([v % Q for v in c], tp) for tp in pk["t"]]
    w_approx = [psub(a, b) for a, b in zip(az, ct)]
    w1 = [high_bits(p) for p in w_approx]
    return shake_256(mu + pack_w1(w1)).digest(32) == c_tilde


def average_attempts(sk, count=60, gamma1=GAMMA1):
    total = 0
    for i in range(count):
        total += sign(sk, b"message %d" % i, gamma1=gamma1)[2]
    return total / count


def predicted_attempts(n, k, l, beta, gamma1, gamma2):
    """Expected loop count 1 / (P[z ok] * P[low bits ok]).

    For a fixed |c s1| <= beta, every mask y that keeps |z| < gamma1 - beta is equally likely,
    so each coefficient passes with probability (2 (gamma1 - beta) - 1) / (2 gamma1) no matter
    what s1 is. That independence is exactly what stops z from leaking s1. The low-bits check is
    modelled the same way, treating the low bits as uniform in (-gamma2, gamma2]."""
    p_z = ((2 * (gamma1 - beta) - 1) / (2 * gamma1)) ** (l * n)
    p_r = ((2 * (gamma2 - beta) - 1) / (2 * gamma2)) ** (k * n)
    return 1 / (p_z * p_r)


# ---------- what leaks without rejection ----------
def conj(c):
    """c(x^-1) in Z[x]/(x^n+1): c0 - c_{n-1} x - ... - c_1 x^{n-1}."""
    return [c[0]] + [-c[N - i] for i in range(1, N)]


def leak_demo(gamma=30, count=5000):
    """One secret polynomial s, masks y in [-gamma, gamma], no rejection. Average c~ z / tau."""
    st = Stream(b"leak-demo")
    s = st.poly(-ETA, ETA)
    acc = [0] * N
    for i in range(count):
        y = st.poly(-gamma, gamma)
        c = sample_in_ball(b"challenge %d" % i)
        z = [a + b for a, b in zip(y, small_mul(c, s))]
        cz = small_mul(conj(c), z)
        acc = [a + b for a, b in zip(acc, cz)]
    guess = [round(a / (count * TAU)) for a in acc]
    return s, guess


def main() -> None:
    pk, sk = keygen(b"lab14 demo seed")
    msg = b"pay 10 euros to Bob"
    c_tilde, z, attempts = sign(sk, msg)
    print(f"ring R_q = Z_q[x]/(x^{N} + 1), q = {Q}, k = {K}, l = {L}")
    print(f"beta = tau * eta = {BETA}; accept only if |z| < {GAMMA1 - BETA} and |low bits| < {GAMMA2 - BETA}")
    print(f"signed after {attempts} attempt(s); max |z| = {max(inf_norm(p) for p in z)}")
    print("verify(original message):", verify(pk, msg, (c_tilde, z)))
    print("verify(altered message):", verify(pk, b"pay 99 euros to Bob", (c_tilde, z)))
    bad = [list(p) for p in z]
    bad[0][0] += 1
    print("verify(z tampered by +1):", verify(pk, msg, (c_tilde, bad)))
    print(f"average attempts over 60 signatures: {average_attempts(sk):.2f} "
          f"(predicted {predicted_attempts(N, K, L, BETA, GAMMA1, GAMMA2):.2f}; the toy is too small to reject often)")
    print(f"tight mask gamma1 = 250: average {average_attempts(sk, 200, 250):.2f}, "
          f"predicted {predicted_attempts(N, K, L, BETA, 250, GAMMA2):.2f}")
    print(f"ML-DSA-44 sizes (n=256, k=l=4, beta=78): predicted {predicted_attempts(256, 4, 4, 78, GAMMA1, GAMMA2):.2f} "
          f"loops; FIPS 204 states 4.25")
    s, guess = leak_demo()
    print("leak demo (gamma = 30, no rejection, 5000 signatures):")
    print("  secret   :", s)
    print("  recovered:", guess, "match:", s == guess)


if __name__ == "__main__":
    main()
