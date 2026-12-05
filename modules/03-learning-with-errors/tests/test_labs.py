import pathlib
import pytest
from labcheck import check_expected_output, HAVE_REF  # noqa: F401
import lwe_edu as L
import solutions_m03 as S

LABS = pathlib.Path(__file__).resolve().parents[1] / "labs"


PARAMS = sorted(LABS.glob("lab[0-9][0-9]_*.py"))


@pytest.mark.parametrize("path", PARAMS, ids=lambda p: p.name)
def test_lab_output_matches_documented_expected_output(path):
    check_expected_output(path)


def test_worked_example_numbers():
    t = L.trace(L.DEFAULT_A, L.DEFAULT_S, L.DEFAULT_E, L.DEFAULT_Q, L.DEFAULT_R, L.DEFAULT_M)
    assert t["sA"] == [26, 18, 25]
    assert t["b"] == [27, 17, 27]
    assert t["u"] == [7, 6] and t["v"] == 6
    assert t["su"] == 51 and t["d"] == 19
    assert t["noise"] == 3 and t["bit"] == 1

def test_cancellation_identity_all_r():
    from itertools import product
    q = L.DEFAULT_Q
    b = L.keygen(L.DEFAULT_A, L.DEFAULT_S, L.DEFAULT_E, q)
    for m in (0, 1):
        for r in product((0, 1), repeat=3):
            u, v = L.encrypt(L.DEFAULT_A, b, list(r), m, q)
            d, bit = L.decrypt(L.DEFAULT_S, u, v, q)
            noise = L.dot(L.DEFAULT_E, list(r))
            assert d == (m * q // 2 + noise) % q
            assert bit == m

def test_threshold_is_q_over_4():
    q = 32
    for noise in range(-12, 13):
        d = (16 + noise) % q            # a "1" bit with this much noise
        assert (L.decode_bit(d, q) == 1) == (abs(noise) < q // 4)

def test_odd_modulus_rejected():
    with pytest.raises(ValueError):
        L.encrypt([[1]], [1], [1], 1, 31)

def test_dimension_errors():
    with pytest.raises(ValueError):
        L.vec_times_mat([1, 2, 3], [[1, 2], [3, 4]])
    with pytest.raises(ValueError):
        L.mat_times_vec([[1, 2]], [1])

def test_solutions():
    assert S.sol_5_3() == 16 and S.sol_6_2() is True
    assert S.sol_7_1() == 3 and S.sol_7_2() == 15
    assert S.sol_8_1() == [] and S.sol_8_3() == 32 ** 20

def test_bruteforce_finds_secret():
    import lab08_bruteforce_weak_lwe as l8
    b = L.keygen(L.DEFAULT_A, L.DEFAULT_S, L.DEFAULT_E, L.DEFAULT_Q)
    hits = l8.brute_force(L.DEFAULT_A, b, L.DEFAULT_Q, 2)
    assert L.DEFAULT_S in hits
    assert l8.brute_force(L.DEFAULT_A, b, L.DEFAULT_Q, 0) == []
