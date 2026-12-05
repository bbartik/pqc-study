import pathlib
import pytest
from labcheck import check_expected_output, HAVE_REF  # noqa: F401
import solutions_m01 as S

LABS = pathlib.Path(__file__).resolve().parents[1] / "labs"


PARAMS = sorted(LABS.glob("lab[0-9][0-9]_*.py"))


@pytest.mark.parametrize("path", PARAMS, ids=lambda p: p.name)
def test_lab_output_matches_documented_expected_output(path):
    check_expected_output(path)


def test_solutions():
    assert S.sol_1_1() == 14 and S.sol_1_3() == 34
    assert S.sol_1_2() == list(range(0, 32, 2))
    assert S.sol_2_1() == (3, 4) and S.sol_2_2() is True
    assert S.sol_3_1() == [3, 5] and S.sol_3_2() is None


# ---- lab 26: primes, inverses, exponentiation ----
import lab26_primes_inverses_exponentiation as l26  # noqa: E402


def test_sieve_matches_trial_division():
    assert l26.sieve(200) == [n for n in range(200 + 1) if l26.is_prime(n)]
    assert not l26.is_prime(1) and not l26.is_prime(0) and l26.is_prime(3329)


def test_ext_gcd_bezout_identity():
    import math
    for a, b in ((17, 3329), (240, 46), (12, 18), (1, 1), (0, 5)):
        g, x, y = l26.ext_gcd(a, b)
        assert g == math.gcd(a, b) and a * x + b * y == g


def test_inverse_exhaustive_and_failure():
    for q in (7, 3329 // 1):
        for a in range(1, 50):
            if a % q:
                assert a * l26.inverse(a, q) % q == 1
    with pytest.raises(ValueError):
        l26.inverse(6, 9)
    with pytest.raises(ValueError):
        l26.inverse(0, 7)


def test_fast_pow_matches_builtin_and_counts():
    for a, e, q in ((3, 1000, 3329), (7, 0, 11), (2, 255, 97), (5, 3328, 3329)):
        assert l26.fast_pow(a, e, q)[0] == pow(a, e, q)
    assert l26.fast_pow(3, 1000, 3329)[1] == 16
    with pytest.raises(ValueError):
        l26.fast_pow(2, -1, 5)


def test_fermat_inverse_and_fermat_liar():
    assert pow(7, 3327, 3329) == l26.inverse(7, 3329)
    assert pow(4, 14, 15) == 1 and not l26.is_prime(15)


def test_lab26_solutions():
    assert S.sol_26_1() == 1175 and S.sol_26_2() == (391, 16) and S.sol_26_3() is True
