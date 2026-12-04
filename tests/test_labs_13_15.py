import pathlib, re, subprocess, sys
import pytest
import lab13_sis_toy as l13
import lab14_toy_lattice_signature as l14
import lab15_hash_based_signatures as l15
import solutions_13_15 as S

LABS = pathlib.Path(__file__).resolve().parent.parent / "labs"
FILES = sorted(LABS.glob("lab1[3-5]_*.py"))


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.name)
def test_lab_output_matches_documented_expected_output(path):
    src = path.read_text()
    block = re.search(r"Expected output\n(.*?)\n\nExercises", src, re.S).group(1)
    out = subprocess.run([sys.executable, path.name], cwd=LABS, capture_output=True, text=True, check=True).stdout
    got = "\n".join(("  " + l).rstrip() for l in out.rstrip("\n").split("\n"))
    assert got == block


def test_sis_solutions_really_are_in_the_kernel():
    A = l13.make_matrix()
    sols, _ = l13.short_kernel(A, 1)
    assert sols and all(max(map(abs, z)) <= 1 and any(z) and not any(l13.mat_vec(A, z)) for z in sols)
    x, xp, h = l13.ajtai_collision(A)
    assert x != xp and l13.mat_vec(A, x) == l13.mat_vec(A, xp) == h


def test_signature_roundtrip_and_rejections():
    pk, sk = l14.keygen(b"test seed")
    for i in range(10):
        msg = b"m%d" % i
        c, z, _ = l14.sign(sk, msg)
        assert l14.verify(pk, msg, (c, z))
        assert not l14.verify(pk, msg + b"x", (c, z))
        bad = [list(p) for p in z]
        bad[1][3] -= 1
        assert not l14.verify(pk, msg, (c, bad))
    other_pk, _ = l14.keygen(b"other seed")
    c, z, _ = l14.sign(sk, b"hello")
    assert not l14.verify(other_pk, b"hello", (c, z))


def test_verifier_recovers_commitment_high_bits():
    """A z - c t = w - c s2 has the same high bits as w when the low-bits check passed."""
    pk, sk = l14.keygen(b"hb seed")
    A = l14.expand_a(sk["rho"])
    for attempt in range(1, 6):
        st = l14.Stream(b"y%d" % attempt)
        y = [st.poly(-l14.GAMMA1 + 1, l14.GAMMA1) for _ in range(l14.L)]
        w = l14.mat_vec(A, y)
        c = l14.sample_in_ball(b"c%d" % attempt)
        z = [[a + b for a, b in zip(yp, l14.small_mul(c, sp))] for yp, sp in zip(y, sk["s1"])]
        az = l14.mat_vec(A, [[v % l14.Q for v in p] for p in z])
        ct = [l14.pmul([v % l14.Q for v in c], tp) for tp in pk["t"]]
        approx = [l14.psub(a, b) for a, b in zip(az, ct)]
        cs2 = [l14.small_mul(c, sp) for sp in sk["s2"]]
        exact = [l14.psub(wp, [v % l14.Q for v in cp]) for wp, cp in zip(w, cs2)]
        assert approx == exact


def test_challenge_shape():
    for i in range(20):
        c = l14.sample_in_ball(b"x%d" % i)
        assert len(c) == l14.N
        assert sum(abs(v) for v in c) == l14.TAU and set(c) <= {-1, 0, 1}


def test_decompose_reconstructs():
    for r in (0, 1, 95232, 190464, 190465, l14.Q - 1, l14.Q - 2, 123456, 5000000):
        r1, r0 = l14.decompose(r)
        assert (r1 * l14.ALPHA + r0) % l14.Q == r % l14.Q
        assert -l14.GAMMA2 <= r0 <= l14.GAMMA2


def test_rejection_estimate_matches_fips_204_expected_repetitions():
    est = l14.predicted_attempts(256, 4, 4, 78, 1 << 17, (l14.Q - 1) // 88)
    assert abs(est - 4.25) / 4.25 < 0.05  # FIPS 204 Table 1 lists 4.25 for ML-DSA-44


def test_slh_dsa_sizes_match_fips_205():
    expected = {"SLH-DSA-128s": 7856, "SLH-DSA-128f": 17088, "SLH-DSA-192s": 16224,
                "SLH-DSA-192f": 35664, "SLH-DSA-256s": 29792, "SLH-DSA-256f": 49856}
    for name, sig in expected.items():
        assert l15.sizes(name)[1] == sig


def test_merkle_roundtrip_all_leaves():
    seed, sk = b"seed", b"sk"
    signer = l15.StatefulSigner(seed, sk)
    for i in range(8):
        msg = b"message %d" % i
        sig = signer.sign(msg)
        assert sig[0] == i and l15.verify(seed, signer.root, msg, sig)
        assert not l15.verify(seed, signer.root, msg + b"!", sig)
    with pytest.raises(RuntimeError):
        signer.sign(b"ninth")


def test_checksum_blocks_single_signature_extension():
    assert S.sol_15_1() == 0


def test_solutions():
    one, two = S.sol_13_1()
    assert two > one
    assert S.sol_13_2() == 11
    orig, zero = S.sol_13_3()
    assert zero > orig
    a, b = S.sol_14_1()
    assert b > a
    assert S.sol_14_2() < 0.5
    match, needed = S.sol_14_3()
    assert match is False and needed > 1e10
    r = S.sol_15_2()
    assert r["length"] == 68 and r["sig_bytes"] == 1088
    assert S.sol_15_3() == 16224
