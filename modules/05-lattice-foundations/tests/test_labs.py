import pathlib
import random
from fractions import Fraction
import pytest
from labcheck import check_expected_output
import lab28_good_and_bad_bases as l28
import solutions_m05 as S

LABS = pathlib.Path(__file__).resolve().parents[1] / "labs"


@pytest.mark.parametrize("path", sorted(LABS.glob("lab[0-9][0-9]_*.py")), ids=lambda p: p.name)
def test_lab_output_matches_documented_expected_output(path):
    check_expected_output(path)


def test_unimodular_change_keeps_the_lattice():
    assert l28.det2(l28.U) in (1, -1)
    bad = l28.matmul(l28.U, l28.GOOD)
    assert abs(l28.det2(bad)) == abs(l28.det2(l28.GOOD))
    # every vector of the bad basis is an integer combination of the good one
    for row in bad:
        c = [Fraction(row[0] * l28.GOOD[1][1] - row[1] * l28.GOOD[1][0], l28.det2(l28.GOOD)),
             Fraction(l28.GOOD[0][0] * row[1] - l28.GOOD[0][1] * row[0], l28.det2(l28.GOOD))]
        assert all(x.denominator == 1 for x in c)


def test_hadamard_ratio_orders_the_bases():
    bad = l28.matmul(l28.U, l28.GOOD)
    assert l28.hadamard_ratio(l28.GOOD) > 0.99 > 0.2 > l28.hadamard_ratio(bad)
    assert abs(l28.hadamard_ratio([[3, 0], [0, 5]]) - 1) < 1e-12


def test_babai_exact_on_lattice_points_and_good_beats_bad():
    bad = l28.matmul(l28.U, l28.GOOD)
    rng = random.Random(3)
    g = b = 0
    for _ in range(500):
        a, c = rng.randint(-10, 10), rng.randint(-10, 10)
        v = [a * 7 - c, a + 6 * c]
        assert l28.babai_round(l28.GOOD, [Fraction(x) for x in v]) == v
        t = [Fraction(v[0] + rng.uniform(-2, 2)), Fraction(v[1] + rng.uniform(-2, 2))]
        g += l28.babai_round(l28.GOOD, t) == v
        b += l28.babai_round(bad, t) == v
    assert g == 500 and b < 450  # failure case: the bad basis misses many targets


def test_gauss_reduction_finds_shortest_vector():
    bad = l28.matmul(l28.U, l28.GOOD)
    red, steps = l28.gauss_reduce(bad)
    sv = l28.shortest_vector_bruteforce(l28.GOOD)
    assert abs(l28.norm(red[0]) - l28.norm(sv)) < 1e-9 and steps > 0
    assert abs(abs(l28.det2(red)) - 43) < 1e-9


def test_solutions():
    assert S.sol_28_1() == (1, 0.142) and S.sol_28_2() < 0.5
