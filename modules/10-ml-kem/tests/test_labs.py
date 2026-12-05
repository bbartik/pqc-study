import pathlib
import pytest
from labcheck import check_expected_output, HAVE_REF  # noqa: F401
import lab11_mlkem_internals as l11
import solutions_m10 as S

LABS = pathlib.Path(__file__).resolve().parents[1] / "labs"


PARAMS = [pytest.param(p, marks=pytest.mark.skipif(not HAVE_REF, reason="kyber-py missing")) if "lab12" in p.name else p
          for p in sorted(LABS.glob("lab[0-9][0-9]_*.py"))]


@pytest.mark.parametrize("path", PARAMS, ids=lambda p: p.name)
def test_lab_output_matches_documented_expected_output(path):
    check_expected_output(path)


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
    assert S.sol_11_1()[0] == 704
    assert S.sol_11_2() is True and S.sol_11_3() is True
    if HAVE_REF:
        assert S.sol_12_1() is True
