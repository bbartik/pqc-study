"""Lab 27: Learning Parity with Noise (LPN), and noise margins as in PAM4 signalling.

EDUCATIONAL ONLY. Standard library only. Tiny parameters, fixed seed. Not for production.
Run: python3 lab27_lpn_and_noise_margins.py

Learning objectives
  * Define LPN, the mod-2 cousin of LWE, and solve it exactly when there is no noise.
  * Measure why even a little noise breaks Gaussian elimination, and match the measurement to (1 - tau)^n.
  * Attack small LPN by guessing an error-free subset of equations, and count the cost.
  * Compare decision margins for PAM2 and PAM4 signalling, and see LWE decryption as a PAM2 decision on a circle.

Mathematical background
  LPN: secret s in {0,1}^n. Each sample is (a, b) with a random in {0,1}^n and
  b = <a, s> + e (mod 2), where e = 1 with probability tau and 0 otherwise.
  With tau = 0, any n independent samples give a linear system over GF(2); Gaussian elimination
  returns s. With noise, a solution built from n samples is correct only if all n samples are error-free,
  probability (1 - tau)^n, and you cannot tell which solutions are right without checking more samples.
  Trying random subsets until one agrees with most samples costs about (1 - tau)^(-n) attempts,
  exponential in n. Blum, Kalai and Wasserman gave a faster, still sub-exponential, algorithm.
  Signal analogy. A receiver decides a symbol by which level the noisy value is nearest.
  If neighbouring levels are 2d apart, a decision is wrong when the noise exceeds d (the margin).
  PAM2 with levels -3 and +3 has margin 3. PAM4 with levels -3, -1, +1, +3 has margin 1,
  so at the same peak amplitude it fails far more often. For Gaussian noise with standard deviation
  sigma, the chance of exceeding the margin d is Qf(d / sigma), where Qf(x) = erfc(x / sqrt(2)) / 2.
  LWE decryption is a PAM2 decision on a circle: a bit is stored at 0 or q/2, noise must stay below q/4.

Expected output
  secret s = [1, 1, 1, 0, 0, 0, 1, 1]
  no noise: elimination recovers s: True
  tau = 0.125: elimination on 8 fresh noisy samples is right 7064/20000 = 0.353; (1 - tau)^n = 0.344
  subset attack recovered s: True after 15 tries; expected about 10.0 (an n x n matrix over GF(2) is invertible with probability 0.290)
  brute force over all secrets would try up to 256
  signal margins at the same peak amplitude 3: PAM2 margin 3, PAM4 margin 1
  sigma = 0.5: PAM2 SER 0.0000 (sim 0.0000)   PAM4 SER 0.0341 (sim 0.0336)
  sigma = 1.0: PAM2 SER 0.0013 (sim 0.0014)   PAM4 SER 0.2380 (sim 0.2364)
  sigma = 1.5: PAM2 SER 0.0228 (sim 0.0229)   PAM4 SER 0.3787 (sim 0.3798)
  LWE bit decision on a circle: levels 0 and 1664, margin q/4 = 832; noise above 832 flips the bit

Exercises
  1. Set TAU to 0.25. Predict (1 - tau)^n for n = 8 and check it against the lab's measurement.
  2. Raise N to 14. How does the number of subset guesses grow, and what does that say about parameter size?
  3. At what sigma does PAM4 reach the symbol error rate PAM2 has at sigma = 1? (Use ser_pam4.)
"""
import math
import random

TAU = 0.125
N = 8


def solve_gf2(rows, rhs):
    """Solve A x = rhs over GF(2). Return x, or None if A is singular."""
    n = len(rows[0])
    M = [r[:] + [b] for r, b in zip(rows, rhs)]
    for c in range(n):
        piv = next((i for i in range(c, len(M)) if M[i][c]), None)
        if piv is None:
            return None
        M[c], M[piv] = M[piv], M[c]
        for i in range(len(M)):
            if i != c and M[i][c]:
                M[i] = [x ^ y for x, y in zip(M[i], M[c])]
    return [M[i][n] for i in range(n)]


def lpn_samples(s, m, tau, rng):
    out = []
    for _ in range(m):
        a = [rng.randint(0, 1) for _ in s]
        e = 1 if rng.random() < tau else 0
        out.append((a, (sum(x * y for x, y in zip(a, s)) + e) % 2))
    return out


def agreement(s, samples):
    return sum((sum(x * y for x, y in zip(a, s)) % 2) == b for a, b in samples) / len(samples)


def subset_attack(samples, n, rng, max_tries=100000):
    """Pick n random samples, solve, accept if the candidate agrees with 80% or more of ALL samples."""
    for tries in range(1, max_tries + 1):
        idx = rng.sample(range(len(samples)), n)
        cand = solve_gf2([samples[i][0] for i in idx], [samples[i][1] for i in idx])
        if cand is not None and agreement(cand, samples) >= 0.8:
            return cand, tries
    return None, max_tries


def p_nonsingular(n):
    """Probability that a uniformly random n x n matrix over GF(2) is invertible."""
    p = 1.0
    for i in range(1, n + 1):
        p *= 1 - 2.0 ** -i
    return p


def Qf(x):
    return math.erfc(x / math.sqrt(2)) / 2


def ser_pam2(sigma, amp=3.0):
    return Qf(amp / sigma)


def ser_pam4(sigma, amp=3.0):
    return 1.5 * Qf((amp / 3) / sigma)


def simulate_ser(levels, sigma, rng, trials=200000):
    errs = 0
    for _ in range(trials):
        tx = rng.choice(levels)
        rx = tx + rng.gauss(0, sigma)
        errs += min(levels, key=lambda L: abs(rx - L)) != tx
    return errs / trials


def main() -> None:
    rng = random.Random(27)
    s = [rng.randint(0, 1) for _ in range(N)]
    print("secret s =", s)
    clean = lpn_samples(s, 40, 0.0, rng)
    got = None
    while got is None:  # first n samples may be dependent; try subsets until the system is nonsingular
        idx = rng.sample(range(40), N)
        got = solve_gf2([clean[i][0] for i in idx], [clean[i][1] for i in idx])
    print("no noise: elimination recovers s:", got == s)
    ok = trials = 0
    while trials < 20000:
        fresh = lpn_samples(s, N, TAU, rng)
        cand = solve_gf2([a for a, _ in fresh], [b for _, b in fresh])
        if cand is None:
            continue
        trials += 1
        ok += cand == s
    print(f"tau = {TAU}: elimination on {N} fresh noisy samples is right {ok}/{trials} = {ok / trials:.3f}; (1 - tau)^n = {(1 - TAU) ** N:.3f}")
    noisy = lpn_samples(s, 64, TAU, rng)
    cand, tries = subset_attack(noisy, N, rng)
    expected = 1 / ((1 - TAU) ** N * p_nonsingular(N))
    print(f"subset attack recovered s: {cand == s} after {tries} tries; expected about {expected:.1f} (an n x n matrix over GF(2) is invertible with probability {p_nonsingular(N):.3f})")
    print(f"brute force over all secrets would try up to {2 ** N}")
    print("signal margins at the same peak amplitude 3: PAM2 margin 3, PAM4 margin 1")
    for sigma in (0.5, 1.0, 1.5):
        sim2 = simulate_ser([-3, 3], sigma, rng)
        sim4 = simulate_ser([-3, -1, 1, 3], sigma, rng)
        print(f"sigma = {sigma}: PAM2 SER {ser_pam2(sigma):.4f} (sim {sim2:.4f})   PAM4 SER {ser_pam4(sigma):.4f} (sim {sim4:.4f})")
    q = 3329
    print(f"LWE bit decision on a circle: levels 0 and {q // 2}, margin q/4 = {q // 4}; noise above {q // 4} flips the bit")


if __name__ == "__main__":
    main()
