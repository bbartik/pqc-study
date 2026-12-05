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


# ---- lab 27: LPN and noise margins ----
import random as _random  # noqa: E402
import math as _math  # noqa: E402
import lab27_lpn_and_noise_margins as l27  # noqa: E402


def test_gf2_solver_and_singular_matrix():
    s = [1, 0, 1, 1]
    rows = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [1, 1, 1, 1]]
    rhs = [sum(a * b for a, b in zip(r, s)) % 2 for r in rows]
    assert l27.solve_gf2(rows, rhs) == s
    assert l27.solve_gf2([[1, 1], [1, 1]], [0, 0]) is None


def test_noiseless_lpn_always_solvable_and_noisy_fails_often():
    rng = _random.Random(1)
    s = [rng.randint(0, 1) for _ in range(8)]
    good = bad = 0
    for _ in range(3000):
        for tau in (0.0, 0.125):
            f = l27.lpn_samples(s, 8, tau, rng)
            c = l27.solve_gf2([a for a, _ in f], [b for _, b in f])
            if c is None:
                continue
            if tau == 0.0:
                assert c == s
            else:
                good += c == s
                bad += c != s
    assert 0.30 < good / (good + bad) < 0.40  # about (1 - tau)^8 = 0.344


def test_p_nonsingular_known_values():
    assert abs(l27.p_nonsingular(1) - 0.5) < 1e-12
    assert abs(l27.p_nonsingular(2) - 0.375) < 1e-12
    assert 0.288 < l27.p_nonsingular(30) < 0.289


def test_pam_formulas_match_simulation_and_order():
    rng = _random.Random(2)
    assert abs(l27.Qf(0) - 0.5) < 1e-12
    for sigma in (0.5, 1.0):
        assert abs(l27.simulate_ser([-3, 3], sigma, rng, 40000) - l27.ser_pam2(sigma)) < 0.01
        assert abs(l27.simulate_ser([-3, -1, 1, 3], sigma, rng, 40000) - l27.ser_pam4(sigma)) < 0.01
    assert l27.ser_pam4(1.0) > l27.ser_pam2(1.0)


def test_lab27_solutions():
    assert S.sol_27_1() == 0.1001 and S.sol_27_2()[1] > S.sol_27_2()[0] and 0.2 < S.sol_27_3() < 0.5
