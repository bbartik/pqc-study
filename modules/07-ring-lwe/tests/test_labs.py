import pathlib
import random
import pytest
from labcheck import check_expected_output
import lab29_ring_lwe_toy as l29
from lab09_polynomial_arithmetic import poly_mul_ring
import solutions_m07 as S

LABS = pathlib.Path(__file__).resolve().parents[1] / "labs"


@pytest.mark.parametrize("path", sorted(LABS.glob("lab[0-9][0-9]_*.py")), ids=lambda p: p.name)
def test_lab_output_matches_documented_expected_output(path):
    check_expected_output(path)


def test_negacyclic_matrix_equals_ring_product():
    rng = random.Random(1)
    for _ in range(50):
        a, s = l29.rand_poly(rng), l29.rand_poly(rng)
        assert l29.matvec(l29.negacyclic_matrix(a), s) == poly_mul_ring(a, s, l29.Q)


def test_four_by_four_matrix_from_the_chapter():
    M = l29.negacyclic_matrix([1, 2, 3, 4], 3329)
    centered = [[l29.centered(x) for x in row] for row in M]
    assert centered == [[1, -4, -3, -2], [2, 1, -4, -3], [3, 2, 1, -4], [4, 3, 2, 1]]


def test_encrypt_decrypt_round_trip():
    rng = random.Random(7)
    for _ in range(100):
        pk, s = l29.keygen(rng)
        m = [rng.randint(0, 1) for _ in range(l29.N)]
        u, v = l29.encrypt(pk, m, rng)
        assert l29.decrypt(s, u, v)[0] == m


def test_wrong_key_does_not_decrypt():
    rng = random.Random(8)
    pk, s = l29.keygen(rng)
    _, other = l29.keygen(rng)
    wrong = 0
    for _ in range(50):
        m = [rng.randint(0, 1) for _ in range(l29.N)]
        u, v = l29.encrypt(pk, m, rng)
        wrong += l29.decrypt(other, u, v)[0] != m
    assert wrong > 40


def test_too_much_noise_causes_failures():
    rng = random.Random(9)
    noise = lambda r: l29.uniform_poly(r, 40)
    fails = 0
    for _ in range(60):
        pk, s = l29.keygen(rng, noise)
        m = [rng.randint(0, 1) for _ in range(l29.N)]
        u, v = l29.encrypt(pk, m, rng, noise)
        fails += l29.decrypt(s, u, v)[0] != m
    assert fails > 40


def test_solutions():
    assert S.sol_29_1() == [5, 85, 341, 1365] and S.sol_29_3() == (256, 65536)
    assert [[l29.centered(x) for x in row] for row in S.sol_29_2()][0] == [1, -4, -3, -2]
