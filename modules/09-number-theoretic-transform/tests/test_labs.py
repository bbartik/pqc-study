import pathlib
import random
import pytest
from labcheck import check_expected_output
import lab30_ntt_from_scratch as l30
from lab09_polynomial_arithmetic import poly_mul_ring
import solutions_m09 as S

LABS = pathlib.Path(__file__).resolve().parents[1] / "labs"


@pytest.mark.parametrize("path", sorted(LABS.glob("lab[0-9][0-9]_*.py")), ids=lambda p: p.name)
def test_lab_output_matches_documented_expected_output(path):
    check_expected_output(path)


def test_find_psi_is_a_primitive_2n_th_root():
    for q, n in ((17, 8), (97, 8), (12289, 256), (7681, 256), (8380417, 256)):
        psi = l30.find_psi(q, n)
        assert pow(psi, n, q) == q - 1 and pow(psi, 2 * n, q) == 1


def test_find_psi_rejects_ml_kem_modulus():
    with pytest.raises(ValueError):
        l30.find_psi(3329, 256)
    with pytest.raises(ValueError):
        l30.find_psi(17, 16)  # 32 does not divide 16


def test_ntt_multiplication_matches_schoolbook():
    rng = random.Random(4)
    for q, n in ((17, 8), (97, 8), (12289, 64), (7681, 256)):
        psi = l30.find_psi(q, n)
        for _ in range(5):
            a = [rng.randrange(q) for _ in range(n)]
            b = [rng.randrange(q) for _ in range(n)]
            assert l30.poly_mul_ntt(a, b, q, psi) == poly_mul_ring(a, b, q)


def test_ntt_values_are_evaluations_at_roots_and_inverse_round_trips():
    q, n = 17, 8
    psi = l30.find_psi(q, n)
    rng = random.Random(5)
    a = [rng.randrange(q) for _ in range(n)]
    A = l30.ntt(a, q, psi)
    roots = [pow(psi, 2 * i + 1, q) for i in range(n)]
    direct = [sum(c * pow(r, j, q) for j, c in enumerate(a)) % q for r in roots]
    assert sorted(A) == sorted(direct) and l30.intt(A, q, psi) == a


def test_multiplication_count_is_far_below_schoolbook():
    q, n = 12289, 256
    psi = l30.find_psi(q, n)
    l30.Counter.mults = 0
    a = [1] * n
    l30.poly_mul_ntt(a, a, q, psi)
    assert l30.Counter.mults == 4352 < n * n // 10


def test_two_adic_part():
    assert [l30.two_adic(q) for q in (3329, 12289, 8380417)] == [8, 12, 13]
    assert pow(17, 128, 3329) == 3328


def test_solutions():
    assert S.sol_30_1()[1] is True and S.sol_30_2()[0] is True and S.sol_30_3() is True
