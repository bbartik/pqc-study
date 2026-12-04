import pathlib, re, subprocess, sys
import pytest
import lab09_polynomial_arithmetic as l9
import lab10_module_lwe as l10
import lab11_mlkem_internals as l11
import solutions_09_12 as S

LABS = pathlib.Path(__file__).resolve().parent.parent / "labs"
HAVE_REF = True
try:
    import kyber_py  # noqa: F401
except ImportError:
    HAVE_REF = False


@pytest.mark.parametrize("name", ["lab09_polynomial_arithmetic.py", "lab10_module_lwe.py", "lab11_mlkem_internals.py",
                                  pytest.param("lab12_compare_with_reference.py", marks=pytest.mark.skipif(not HAVE_REF, reason="kyber-py missing"))])
def test_lab_output_matches_documented_expected_output(name):
    src = (LABS / name).read_text()
    block = re.search(r"Expected output\n(.*?)\n\nExercises", src, re.S).group(1)
    out = subprocess.run([sys.executable, name], cwd=LABS, capture_output=True, text=True, check=True).stdout
    assert "\n".join(("  " + l).rstrip() for l in out.rstrip("\n").split("\n")) == block


def test_ring_example_from_math_chapter():
    assert l9.poly_mul_ring([1, 2, 0, 3], [4, 0, 1, 0], 17) == [4, 5, 1, 14]


def test_x_to_the_n_is_minus_one():
    n, q = 8, 3329
    xn1 = [0] * n; xn1[n - 1] = 1
    x = [0] * n; x[1] = 1
    assert l9.poly_mul_ring(xn1, x, q) == [q - 1] + [0] * (n - 1)


def test_ring_mul_is_commutative_and_distributive():
    import random
    rng = random.Random(5); q = 3329
    for _ in range(20):
        a, b, c = ([rng.randrange(q) for _ in range(8)] for _ in range(3))
        assert l9.poly_mul_ring(a, b, q) == l9.poly_mul_ring(b, a, q)
        assert l9.poly_mul_ring(a, l9.poly_add(b, c, q), q) == l9.poly_add(l9.poly_mul_ring(a, b, q), l9.poly_mul_ring(a, c, q), q)


def test_module_lwe_roundtrip_many_seeds():
    import random
    for seed in range(40):
        rng = random.Random(seed)
        pk, sk = l10.keygen(rng)
        msg = [rng.randint(0, 1) for _ in range(l10.N)]
        u, v, _ = l10.encrypt(pk, msg, rng)
        assert l10.decrypt(sk, u, v)[0] == msg


@pytest.mark.parametrize("name,sizes", [("ML-KEM-512", (800, 1632, 768)), ("ML-KEM-768", (1184, 2400, 1088)), ("ML-KEM-1024", (1568, 3168, 1568))])
def test_mlkem_sizes_roundtrip_and_rejection(name, sizes):
    d, z, m = bytes(range(32)), bytes(range(32, 64)), bytes(range(64, 96))
    ek, dk = l11.keygen_internal(d, z, name)
    K, c = l11.encaps_internal(ek, m, name)
    assert (len(ek), len(dk), len(c)) == sizes and len(K) == 32
    assert l11.decaps_internal(dk, c, name) == K
    bad = bytearray(c); bad[3] ^= 1
    Kr = l11.decaps_internal(dk, bytes(bad), name)
    assert len(Kr) == 32 and Kr != K
    assert Kr == l11.decaps_internal(dk, bytes(bad), name)      # deterministic


def test_ntt_roundtrip_and_multiplication():
    f, g = l11.sample_ntt(b"x"), l11.sample_ntt(b"y")
    assert l11.ntt_inv(l11.ntt(f)) == f
    school = [0] * 256
    for i in range(256):
        for j in range(256):
            k, sgn = (i + j, 1) if i + j < 256 else (i + j - 256, -1)
            school[k] = (school[k] + sgn * f[i] * g[j]) % 3329
    assert l11.ntt_inv(l11.ntt_mul(l11.ntt(f), l11.ntt(g))) == school


def test_compress_decompress_error_bound():
    for d in (1, 4, 5, 10, 11):
        for x in range(0, 3329, 7):
            y = l11.decompress(l11.compress([x] * 256, d), d)[0]
            err = min((y - x) % 3329, (x - y) % 3329)
            assert err <= (3329 // (1 << (d + 1))) + 1


def test_byte_encode_decode_roundtrip():
    f = l11.sample_ntt(b"enc")
    assert l11.byte_decode(l11.byte_encode(f, 12), 12) == f
    for d in (1, 4, 5, 10, 11):
        g = [x % (1 << d) for x in f]
        assert l11.byte_decode(l11.byte_encode(g, d), d) == g


@pytest.mark.skipif(not HAVE_REF, reason="kyber-py missing")
def test_matches_independent_implementation_on_random_inputs():
    import os
    import lab12_compare_with_reference as l12
    for name in l12.REF:
        for _ in range(3):
            assert all(l12.compare(name, os.urandom(32), os.urandom(32), os.urandom(32)).values())
        assert l12.cross_check(name) == (True, True)


def test_solutions():
    assert S.sol_9_1() == [16, 0, 0, 0] and S.sol_9_2() == [] and S.sol_9_3() == 65536
    r = S.sol_10_1(10)
    assert r[8] == 0 and r[256] > 0
    assert S.sol_10_2() == (9, 4)
    assert S.sol_11_1()[0] == 704
    assert S.sol_11_2() is True and S.sol_11_3() is True
    if HAVE_REF:
        assert S.sol_12_1() is True
