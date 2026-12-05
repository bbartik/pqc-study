import pathlib
import pytest
from labcheck import check_expected_output, HAVE_REF  # noqa: F401
import lab09_polynomial_arithmetic as l9
import solutions_m06 as S

LABS = pathlib.Path(__file__).resolve().parents[1] / "labs"


PARAMS = sorted(LABS.glob("lab[0-9][0-9]_*.py"))


@pytest.mark.parametrize("path", PARAMS, ids=lambda p: p.name)
def test_lab_output_matches_documented_expected_output(path):
    check_expected_output(path)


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

def test_solutions():
    assert S.sol_9_1() == [16, 0, 0, 0] and S.sol_9_2() == [] and S.sol_9_3() == 65536
