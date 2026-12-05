import json
import pathlib
import random
import pytest
from labcheck import check_expected_output
import lab23_lll_and_lwe_attack as l23
import lab24_timing_side_channel as l24
import lab25_acvp_known_answer_tests as l25
import solutions_m13 as S

LABS = pathlib.Path(__file__).resolve().parents[1] / "labs"
DATA = l25.load()
h = bytes.fromhex


@pytest.mark.parametrize("path", sorted(LABS.glob("lab[0-9][0-9]_*.py")), ids=lambda p: p.name)
def test_lab_output_matches_documented_expected_output(path):
    check_expected_output(path)


# ---- lab 23: LLL and the LWE attack ----
def test_lll_output_is_reduced_and_spans_same_lattice():
    pytest.importorskip("numpy")
    rng = random.Random(7)
    for dim in (2, 3, 5):
        B = [[rng.randint(-50, 50) for _ in range(dim)] for _ in range(dim)]
        if abs(round(__import__("numpy").linalg.det(B))) < 1:
            continue
        R = l23.lll(B)
        assert l23.is_lll_reduced(R)
        # same lattice: equal determinant magnitude
        import numpy as np
        assert abs(round(np.linalg.det(R))) == abs(round(np.linalg.det(B)))


def test_lll_shortens_a_skewed_basis():
    R = l23.lll([[1, 0], [1000, 1]])
    assert R == [[1, 0], [0, 1]]


def test_attack_succeeds_with_tiny_noise_and_fails_with_huge_noise():
    rng = random.Random(23)
    A, b, s, e = l23.make_lwe(4, 14, 1, rng)
    res = l23.lwe_attack(A, b)
    assert res is not None and res[0] == s and res[1] == e
    A, b, s, e = l23.make_lwe(4, 14, 32, rng)
    res = l23.lwe_attack(A, b)
    assert res is None or res[0] != s  # failure case: too much noise


def test_matinv_mod_and_singular():
    M = [[1, 2], [3, 4]]
    inv = l23.matinv_mod(M, 97)
    assert all(sum(M[i][k] * inv[k][j] for k in range(2)) % 97 == (i == j) for i in range(2) for j in range(2))
    assert l23.matinv_mod([[1, 2], [2, 4]], 97) is None


# ---- lab 24: timing ----
def test_naive_compare_leaks_prefix_length_and_constant_does_not():
    secret = b"\x01\x02\x03\x04"
    assert l24.naive_equal(secret, b"\x01\x02\xff\xff") == (False, 3)
    assert l24.naive_equal(secret, b"\xff\x02\x03\x04") == (False, 1)
    steps = {l24.constant_steps_equal(secret, bytes(random.Random(i).randrange(256) for _ in range(4)))[1] for i in range(200)}
    assert steps == {4}
    assert l24.constant_steps_equal(secret, secret) == (True, 4)


def test_attack_recovers_naive_secret_but_not_constant():
    rng = random.Random(3)
    secret = bytes(rng.randrange(256) for _ in range(5))
    guess, q = l24.recover_secret(lambda g: l24.naive_equal(secret, g), 5)
    assert guess == secret and q <= 256 * 5
    guess, _ = l24.recover_secret(lambda g: l24.constant_steps_equal(secret, g), 5)
    assert guess != secret


# ---- lab 25: NIST ACVP vectors ----
def test_vector_file_has_provenance_and_counts():
    assert DATA["source"].startswith("https://github.com/usnistgov/ACVP-Server") and len(DATA["commit"]) == 40
    assert {k: len(DATA[k]) for k in ("keyGen", "encapsulation", "decapsulation", "encapsulationKeyCheck", "decapsulationKeyCheck")} == \
        {"keyGen": 15, "encapsulation": 15, "decapsulation": 30, "encapsulationKeyCheck": 30, "decapsulationKeyCheck": 30}


@pytest.mark.parametrize("t", DATA["keyGen"], ids=lambda t: f"{t['set']}-{t['tcId']}")
def test_acvp_keygen(t):
    ek, dk = l25.mk.keygen_internal(h(t["d"]), h(t["z"]), t["set"])
    assert ek == h(t["ek"]) and dk == h(t["dk"])


@pytest.mark.parametrize("t", DATA["encapsulation"], ids=lambda t: f"{t['set']}-{t['tcId']}")
def test_acvp_encapsulation(t):
    K, c = l25.mk.encaps_internal(h(t["ek"]), h(t["m"]), t["set"])
    assert K == h(t["k"]) and c == h(t["c"])


@pytest.mark.parametrize("t", DATA["decapsulation"], ids=lambda t: f"{t['set']}-{t['tcId']}-{t['reason'].split()[0]}")
def test_acvp_decapsulation_including_implicit_rejection(t):
    assert l25.mk.decaps_internal(h(t["dk"]), h(t["c"]), t["set"]) == h(t["k"])


@pytest.mark.parametrize("t", DATA["encapsulationKeyCheck"], ids=lambda t: f"{t['set']}-{t['tcId']}")
def test_acvp_ek_check(t):
    assert l25.ek_check(h(t["ek"]), t["set"]) == t["testPassed"]


@pytest.mark.parametrize("t", DATA["decapsulationKeyCheck"], ids=lambda t: f"{t['set']}-{t['tcId']}")
def test_acvp_dk_check(t):
    assert l25.dk_check(h(t["dk"]), t["set"]) == t["testPassed"]


def test_a_wrong_implementation_fails_the_vectors():
    """Mutation test: break the Barrett-free compress rounding and confirm the KATs notice."""
    orig = l25.mk.compress
    try:
        l25.mk.compress = lambda F, d: [((x << d) // l25.Q) % (1 << d) for x in F]  # floor instead of round
        res = l25.run_all(DATA)
    finally:
        l25.mk.compress = orig
    assert res["encapsulation"][0] < res["encapsulation"][1]


def test_key_check_rejects_wrong_lengths():
    t = DATA["encapsulationKeyCheck"][0]
    assert not l25.ek_check(h(t["ek"])[:-1], t["set"])
    assert not l25.dk_check(b"\x00" * 10, "ML-KEM-768")


def test_solutions():
    assert S.sol_23_1()[1] is True
    assert S.sol_23_3() == {4: [True, True, True], 6: [True, True, False], 8: [True, False, False]}
    ok, q, within, blind = S.sol_24_1()
    assert ok and within and blind == 256 ** 16 // 2
    assert S.sol_25_1() == (True, True, True) and S.sol_25_2() == (True, False)
