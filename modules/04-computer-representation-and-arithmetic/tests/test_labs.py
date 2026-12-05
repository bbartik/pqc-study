import pathlib
import pytest
np = pytest.importorskip("numpy")
from labcheck import check_expected_output
import lab16_integer_overflow as l16
import lab17_numpy_polynomial_arithmetic as l17
import lab18_limbs_reduction_packing as l18
import solutions_m04 as S

LABS = pathlib.Path(__file__).resolve().parents[1] / "labs"


@pytest.mark.parametrize("path", sorted(LABS.glob("lab[0-9][0-9]_*.py")), ids=lambda p: p.name)
def test_lab_output_matches_documented_expected_output(path):
    check_expected_output(path)


def test_wrap_matches_ctypes():
    import ctypes
    for x in (200, 32768, 70000, -1, -40000, 2**31, 2**40 + 5):
        assert l16.wrap_signed(x, 16) == ctypes.c_int16(x).value
        assert l16.wrap_signed(x, 32) == ctypes.c_int32(x).value
        assert l16.wrap_unsigned(x, 16) == ctypes.c_uint16(x).value


def test_safe_width_bounds():
    for m in (0, 1, 127, 128, 3328, 2**31):
        w = l16.safe_width(m)
        assert l16.fits_signed(m, w) and l16.fits_signed(-m, w) and (w == 1 or not (l16.fits_signed(m, w - 1) and l16.fits_signed(-m, w - 1)))
    with pytest.raises(ValueError):
        l16.safe_width(-1)


def test_numpy_matches_schoolbook_and_int16_fails():
    import random
    rng = random.Random(1)
    for n in (4, 8, 16):
        a = [rng.randrange(l17.Q) for _ in range(n)]
        b = [rng.randrange(l17.Q) for _ in range(n)]
        assert l17.poly_mul_numpy(a, b).tolist() == l17.poly_mul_schoolbook(a, b)
    a = [rng.randrange(l17.Q) for _ in range(8)]
    b = [rng.randrange(l17.Q) for _ in range(8)]
    assert l17.poly_mul_numpy(a, b, dtype=np.int16).tolist() != l17.poly_mul_schoolbook(a, b)


def test_x_to_the_n_is_minus_one_in_numpy():
    n = 8
    xn1 = [0] * n; xn1[n - 1] = 1
    x = [0] * n; x[1] = 1
    assert l17.poly_mul_numpy(xn1, x).tolist() == [l17.Q - 1] + [0] * (n - 1)


def test_limb_multiply_matches_python_ints_and_counts_products():
    import random
    rng = random.Random(2)
    for bits in (64, 256, 2048):
        k = bits // 32
        a, b = rng.getrandbits(bits), rng.getrandbits(bits)
        limbs, prods = l18.limb_mul(l18.to_limbs(a, k), l18.to_limbs(b, k))
        assert l18.from_limbs(limbs) == a * b and prods == k * k


def test_barrett_exhaustive_int16():
    for a in range(-32768, 32768):
        t = l18.barrett(a)
        assert (t - a) % l18.Q == 0 and -l18.Q // 2 <= t <= l18.Q // 2


def test_montgomery_reduce_definition():
    for T in range(0, l18.Q * l18.R, 101):
        t = l18.montgomery_reduce(T)
        assert (t * l18.R - T) % l18.Q == 0 and 0 <= t < 2 * l18.Q


def test_pack_round_trip_and_failures():
    import random
    rng = random.Random(3)
    c = [rng.randrange(4096) for _ in range(256)]
    blob = l18.pack12(c)
    assert len(blob) == 384 and l18.unpack12(blob) == c
    with pytest.raises(ValueError):
        l18.pack12([4096, 0])
    with pytest.raises(ValueError):
        l18.pack12([1, 2, 3])
    with pytest.raises(ValueError):
        l18.unpack12(b"\x00" * 5)
    assert 3 * 384 + 32 == 1184


def test_solutions():
    assert S.sol_16_1() == -56 and S.sol_16_2() == 21 and S.sol_16_3() == 182
    assert S.sol_17_1() is False and S.sol_17_2() == 256 * 1664 ** 2
    assert S.sol_18_1() == (256, 65536) and S.sol_18_2() == (-1664, 1664)
