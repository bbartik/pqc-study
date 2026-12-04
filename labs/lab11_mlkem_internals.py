"""Lab 11: ML-KEM internals, written from FIPS 203.

EDUCATIONAL ONLY. NOT FOR PRODUCTION. Standard library only (hashlib for SHA-3/SHAKE).
This is a readable pure-Python transcription of the algorithms in FIPS 203
(https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.203.pdf). It is slow, it is not
constant-time, and it skips the input checks a real module must perform on untrusted
data. Lab 12 checks it byte for byte against a separate implementation.

Learning objectives
  * Follow K-PKE.KeyGen, K-PKE.Encrypt and K-PKE.Decrypt (Algorithms 13 to 15).
  * See the NTT (Algorithms 9 and 10), NTT-domain multiplication (11 and 12),
    sampling (7 and 8), byte encoding (5 and 6) and compression (section 4.2.1).
  * Follow the Fujisaki-Okamoto wrapper: ML-KEM.KeyGen, Encaps and Decaps with
    implicit rejection (Algorithms 16 to 18).
  * Map every FIPS 203 symbol to the simplified LWE variables from the tutorial.

Mathematical background
  Ring R_q = Z_q[x]/(x^256 + 1), q = 3329, polynomials of degree at most 255. A
  public matrix A of k x k ring elements is expanded from a 32-byte seed rho with
  SHAKE128 (SampleNTT). Secrets s, e, r, e1, e2 are sampled from a centered
  binomial distribution with SHAKE256 as the PRF. KeyGen draws two independent
  32-byte values d and z. d is hashed with the parameter k to give rho and sigma;
  z is stored in the decapsulation key and used only for implicit rejection.
  Notation map to the tutorial: t = As + e is "b"; ek = t || rho; u and v are the
  ciphertext parts, compressed to du and dv bits; m is the 32-byte message that
  K-PKE encrypts, which Encaps chooses at random and then hashes with H(ek).

Expected output
  fixed demo inputs: d = 00..1f, z = 20..3f, m = 40..5f (a real KeyGen draws d and z at random)
  ML-KEM-512: k=2 eta1=3 eta2=2 du=10 dv=4
    sizes  ek=800 dk=1632 ct=768 (formulas: 800, 1632, 768)
    ek sha256 3ae268dccc5456ac  ct sha256 81efe66782684851
    Encaps secret 14cace3e48771b31...  Decaps secret 14cace3e48771b31...  match=True
    tampered ciphertext -> secret 32ee1fb3f7bd2915... (no error, differs: True)
  ML-KEM-768: k=3 eta1=2 eta2=2 du=10 dv=4
    sizes  ek=1184 dk=2400 ct=1088 (formulas: 1184, 2400, 1088)
    ek sha256 0b7934c83125c788  ct sha256 dbf4e9aa48b078ad
    Encaps secret 9cddd089ffe70e39...  Decaps secret 9cddd089ffe70e39...  match=True
    tampered ciphertext -> secret dcfc80c6db46ff70... (no error, differs: True)
  ML-KEM-1024: k=4 eta1=2 eta2=2 du=11 dv=5
    sizes  ek=1568 dk=3168 ct=1568 (formulas: 1568, 3168, 1568)
    ek sha256 c7b8fa0aa471d5ae  ct sha256 7c89743960f7c3d1
    Encaps secret 0ad8d1ea1b8dd788...  Decaps secret 0ad8d1ea1b8dd788...  match=True
    tampered ciphertext -> secret 8f2c880890996c58... (no error, differs: True)
  NTT check: ntt_inv(ntt(f)) == f and ntt_mul agrees with schoolbook x^256+1 product:
     True True

Exercises
  1. Change du from 10 to 6 for ML-KEM-768 (do not use the result for anything).
     What happens to the ciphertext size, and does decapsulation still work?
  2. Flip one bit of the ciphertext and decapsulate. Is the output an error?
  3. Why does Encaps hash m together with H(ek) before deriving K and r?
"""
import hashlib

Q, N, ZETA = 3329, 256, 17
PARAMS = {  # FIPS 203 Table 2: (k, eta1, eta2, du, dv)
    "ML-KEM-512": (2, 3, 2, 10, 4),
    "ML-KEM-768": (3, 2, 2, 10, 4),
    "ML-KEM-1024": (4, 2, 2, 11, 5),
}


def G(x): return hashlib.sha3_512(x).digest()          # (K, r) or (rho, sigma)
def H(x): return hashlib.sha3_256(x).digest()
def J(x): return hashlib.shake_256(x).digest(32)       # implicit-rejection key
def PRF(eta, s, b): return hashlib.shake_256(s + bytes([b])).digest(64 * eta)


# ---------- NTT (Algorithms 9 to 12) ----------
def bitrev7(i): return int(f"{i:07b}"[::-1], 2)
ZETAS = [pow(ZETA, bitrev7(i), Q) for i in range(128)]
GAMMAS = [pow(ZETA, 2 * bitrev7(i) + 1, Q) for i in range(128)]


def ntt(f):
    f, i, ln = list(f), 1, 128
    while ln >= 2:
        for start in range(0, N, 2 * ln):
            z = ZETAS[i]; i += 1
            for j in range(start, start + ln):
                t = z * f[j + ln] % Q
                f[j + ln] = (f[j] - t) % Q
                f[j] = (f[j] + t) % Q
        ln //= 2
    return f


def ntt_inv(f):
    f, i, ln = list(f), 127, 2
    while ln <= 128:
        for start in range(0, N, 2 * ln):
            z = ZETAS[i]; i -= 1
            for j in range(start, start + ln):
                t = f[j]
                f[j] = (t + f[j + ln]) % Q
                f[j + ln] = z * (f[j + ln] - t) % Q
        ln *= 2
    return [x * 3303 % Q for x in f]                   # 3303 = 128^-1 mod 3329


def ntt_mul(f, g):
    h = [0] * N
    for i in range(128):
        a0, a1, b0, b1, gam = f[2*i], f[2*i+1], g[2*i], g[2*i+1], GAMMAS[i]
        h[2*i] = (a0 * b0 + a1 * b1 % Q * gam) % Q
        h[2*i+1] = (a0 * b1 + a1 * b0) % Q
    return h


def padd(a, b): return [(x + y) % Q for x, y in zip(a, b)]
def psub(a, b): return [(x - y) % Q for x, y in zip(a, b)]


# ---------- encoding, compression, sampling (Algorithms 5 to 8) ----------
def byte_encode(F, d):
    bits = []
    for a in F:
        bits += [(a >> j) & 1 for j in range(d)]
    return bytes(sum(bits[8 * i + j] << j for j in range(8)) for i in range(len(bits) // 8))


def byte_decode(B, d):
    bits = [(B[i // 8] >> (i % 8)) & 1 for i in range(8 * len(B))]
    F = [sum(bits[i * d + j] << j for j in range(d)) for i in range(N)]
    return [x % Q for x in F] if d == 12 else F


def compress(F, d): return [((x << (d + 1)) + Q) // (2 * Q) % (1 << d) for x in F]
def decompress(F, d): return [((Q * y << 1) + (1 << d)) >> (d + 1) for y in F]


def sample_ntt(seed):
    out, n_bytes = [], 840
    while True:
        stream = hashlib.shake_128(seed).digest(n_bytes)
        out = []
        for p in range(0, len(stream) - 2, 3):
            d1 = stream[p] + 256 * (stream[p + 1] % 16)
            d2 = stream[p + 1] // 16 + 16 * stream[p + 2]
            if d1 < Q: out.append(d1)
            if d2 < Q and len(out) < N: out.append(d2)
            if len(out) == N: return out
        n_bytes += 168


def sample_cbd(B, eta):
    bits = [(B[i // 8] >> (i % 8)) & 1 for i in range(8 * len(B))]
    f = []
    for i in range(N):
        x = sum(bits[2 * i * eta + j] for j in range(eta))
        y = sum(bits[2 * i * eta + eta + j] for j in range(eta))
        f.append((x - y) % Q)
    return f


# ---------- K-PKE (Algorithms 13 to 15) ----------
def k_pke_keygen(d, k, eta1):
    rho, sigma = G(d + bytes([k]))[:32], G(d + bytes([k]))[32:]
    A = [[sample_ntt(rho + bytes([j, i])) for j in range(k)] for i in range(k)]
    nn = 0
    s, e = [], []
    for _ in range(k): s.append(sample_cbd(PRF(eta1, sigma, nn), eta1)); nn += 1
    for _ in range(k): e.append(sample_cbd(PRF(eta1, sigma, nn), eta1)); nn += 1
    s_hat, e_hat = [ntt(p) for p in s], [ntt(p) for p in e]
    t_hat = []
    for i in range(k):
        acc = e_hat[i]
        for j in range(k):
            acc = padd(acc, ntt_mul(A[i][j], s_hat[j]))
        t_hat.append(acc)
    ek = b"".join(byte_encode(t, 12) for t in t_hat) + rho
    dk = b"".join(byte_encode(p, 12) for p in s_hat)
    return ek, dk


def k_pke_encrypt(ek, m, rnd, k, eta1, eta2, du, dv):
    t_hat = [byte_decode(ek[384 * i:384 * (i + 1)], 12) for i in range(k)]
    rho = ek[384 * k:]
    A = [[sample_ntt(rho + bytes([j, i])) for j in range(k)] for i in range(k)]
    nn = 0
    r, e1 = [], []
    for _ in range(k): r.append(sample_cbd(PRF(eta1, rnd, nn), eta1)); nn += 1
    for _ in range(k): e1.append(sample_cbd(PRF(eta2, rnd, nn), eta2)); nn += 1
    e2 = sample_cbd(PRF(eta2, rnd, nn), eta2)
    r_hat = [ntt(p) for p in r]
    u = []
    for i in range(k):
        acc = [0] * N
        for j in range(k):
            acc = padd(acc, ntt_mul(A[j][i], r_hat[j]))      # A transposed
        u.append(padd(ntt_inv(acc), e1[i]))
    mu = decompress(byte_decode(m, 1), 1)
    acc = [0] * N
    for j in range(k):
        acc = padd(acc, ntt_mul(t_hat[j], r_hat[j]))
    v = padd(padd(ntt_inv(acc), e2), mu)
    c1 = b"".join(byte_encode(compress(p, du), du) for p in u)
    c2 = byte_encode(compress(v, dv), dv)
    return c1 + c2


def k_pke_decrypt(dk, c, k, du, dv):
    c1, c2 = c[:32 * du * k], c[32 * du * k:]
    u = [decompress(byte_decode(c1[32 * du * i:32 * du * (i + 1)], du), du) for i in range(k)]
    v = decompress(byte_decode(c2, dv), dv)
    s_hat = [byte_decode(dk[384 * i:384 * (i + 1)], 12) for i in range(k)]
    acc = [0] * N
    for j in range(k):
        acc = padd(acc, ntt_mul(s_hat[j], ntt(u[j])))
    w = psub(v, ntt_inv(acc))
    return byte_encode(compress(w, 1), 1)


# ---------- ML-KEM with the Fujisaki-Okamoto wrapper (Algorithms 16 to 18) ----------
def keygen_internal(d, z, name="ML-KEM-768"):
    k, eta1, *_ = PARAMS[name]
    ek, dk_pke = k_pke_keygen(d, k, eta1)
    return ek, dk_pke + ek + H(ek) + z


def encaps_internal(ek, m, name="ML-KEM-768"):
    k, eta1, eta2, du, dv = PARAMS[name]
    K, r = G(m + H(ek))[:32], G(m + H(ek))[32:]
    return K, k_pke_encrypt(ek, m, r, k, eta1, eta2, du, dv)


def decaps_internal(dk, c, name="ML-KEM-768"):
    k, eta1, eta2, du, dv = PARAMS[name]
    dk_pke, ek = dk[:384 * k], dk[384 * k:768 * k + 32]
    h, z = dk[768 * k + 32:768 * k + 64], dk[768 * k + 64:]
    m2 = k_pke_decrypt(dk_pke, c, k, du, dv)
    K2, r2 = G(m2 + h)[:32], G(m2 + h)[32:]
    K_bar = J(z + c)
    c2 = k_pke_encrypt(ek, m2, r2, k, eta1, eta2, du, dv)
    return K2 if c2 == c else K_bar                     # implicit rejection (not constant-time here)


def main() -> None:
    d, z, m = bytes(range(32)), bytes(range(32, 64)), bytes(range(64, 96))
    print("fixed demo inputs: d = 00..1f, z = 20..3f, m = 40..5f (a real KeyGen draws d and z at random)")
    for name in PARAMS:
        k, eta1, eta2, du, dv = PARAMS[name]
        ek, dk = keygen_internal(d, z, name)
        K, c = encaps_internal(ek, m, name)
        K_back = decaps_internal(dk, c, name)
        bad = bytearray(c); bad[0] ^= 1
        K_rej = decaps_internal(dk, bytes(bad), name)
        print(f"{name}: k={k} eta1={eta1} eta2={eta2} du={du} dv={dv}")
        print(f"  sizes  ek={len(ek)} dk={len(dk)} ct={len(c)} (formulas: {384*k+32}, {768*k+96}, {32*(du*k+dv)})")
        print(f"  ek sha256 {hashlib.sha256(ek).hexdigest()[:16]}  ct sha256 {hashlib.sha256(c).hexdigest()[:16]}")
        print(f"  Encaps secret {K.hex()[:16]}...  Decaps secret {K_back.hex()[:16]}...  match={K == K_back}")
        print(f"  tampered ciphertext -> secret {K_rej.hex()[:16]}... (no error, differs: {K_rej != K})")
    print("NTT check: ntt_inv(ntt(f)) == f and ntt_mul agrees with schoolbook x^256+1 product:")
    f = sample_ntt(b"a"); g = sample_ntt(b"b")
    school = [0] * N
    for i in range(N):
        for j in range(N):
            if i + j < N: school[i + j] = (school[i + j] + f[i] * g[j]) % Q
            else: school[i + j - N] = (school[i + j - N] - f[i] * g[j]) % Q
    print("  ", ntt_inv(ntt(f)) == f, ntt_inv(ntt_mul(ntt(f), ntt(g))) == school)


if __name__ == "__main__":
    main()
