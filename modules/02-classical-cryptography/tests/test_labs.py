import math
import pathlib
import pytest
from labcheck import check_expected_output
import lab19_diffie_hellman as l19
import lab20_textbook_rsa as l20
import lab21_elliptic_curve_toy as l21
import lab22_order_finding_and_shor as l22
import solutions_m02 as S

LABS = pathlib.Path(__file__).resolve().parents[1] / "labs"


@pytest.mark.parametrize("path", sorted(LABS.glob("lab[0-9][0-9]_*.py")), ids=lambda p: p.name)
def test_lab_output_matches_documented_expected_output(path):
    check_expected_output(path)


def test_dh_agreement_and_dlog_methods_agree():
    p, g = 23, 5
    assert pow(pow(g, 15, p), 6, p) == pow(pow(g, 6, p), 15, p) == 2
    for a in range(1, 22):
        A = pow(g, a, p)
        assert pow(g, l19.brute_force_dlog(g, A, p)[0], p) == A
        assert pow(g, l19.bsgs(g, A, p)[0], p) == A
    with pytest.raises(ValueError):
        l19.brute_force_dlog(2, 5, 7)  # 5 is not a power of 2 mod 7


def test_rsa_roundtrip_and_failures():
    pub, d = l20.keygen(61, 53, 17)
    assert pub == (3233, 17) and d == 2753
    assert l20.encrypt(65, pub) == 2790
    for m in range(0, 3233, 37):
        assert l20.decrypt(l20.encrypt(m, pub), d, pub[0]) == m
    with pytest.raises(ValueError):
        l20.encrypt(3233, pub)
    with pytest.raises(ValueError):
        l20.keygen(61, 53, 4)  # e not coprime to phi
    # malleability
    c = l20.encrypt(65, pub)
    assert l20.decrypt(c * pow(2, 17, 3233) % 3233, d, 3233) == 130


def test_factoring_methods_find_a_factor():
    for n in (3233, 10007 * 10009, 1000003 * 1000033):
        for f in (l20.trial_division(n)[0], l20.pollard_rho(n)[0]):
            assert 1 < f < n and n % f == 0


def test_curve_group_laws():
    G = l21.G
    assert l21.is_on_curve(G) and l21.order(G) == 19 and l21.scalar_mult(19, G) is None
    pts = [l21.scalar_mult(k, G) for k in range(1, 19)]
    assert len(set(pts)) == 18 and all(l21.is_on_curve(p) for p in pts)
    assert pts[1] == (6, 3) and pts[6] == (0, 6)
    for a in range(1, 19):
        for b in range(1, 19):
            assert l21.scalar_mult(a, l21.scalar_mult(b, G)) == l21.scalar_mult(b, l21.scalar_mult(a, G))
    assert l21.add(G, (5, 16)) is None and l21.add(None, G) == G
    with pytest.raises(ValueError):
        l21.scalar_mult(-1, G)


def test_order_finding_and_shor_classical_step():
    assert l22.order(7, 15) == 4 and l22.factor_from_order(7, 15) == (3, 5)
    assert l22.factor_from_order(14, 15) is None  # a = -1
    assert l22.factor_from_order(4, 21) is None   # odd order
    for a in range(2, 3233):
        if math.gcd(a, 3233) == 1 and l22.factor_from_order(a, 3233):
            p, q = l22.factor_from_order(a, 3233)
            assert p * q == 3233 or {p, q} <= {61, 53}
            break
    with pytest.raises(ValueError):
        l22.order(5, 15)


def test_solutions():
    assert S.sol_19_1() is True and S.sol_19_2()[0] == 11 and S.sol_19_3()[2] is True
    assert S.sol_20_1() == (7467, 5610, 42) and S.sol_20_2() == 500002
    assert S.sol_21_1() == (0, 6) and S.sol_21_2() == 12
    assert S.sol_22_1() == (6, (7, 3)) and S.sol_22_2() == (3, None)
