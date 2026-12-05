import pathlib
import pytest
from labcheck import check_expected_output, HAVE_REF  # noqa: F401
import lab10_module_lwe as l10
import solutions_m08 as S

LABS = pathlib.Path(__file__).resolve().parents[1] / "labs"


PARAMS = sorted(LABS.glob("lab[0-9][0-9]_*.py"))


@pytest.mark.parametrize("path", PARAMS, ids=lambda p: p.name)
def test_lab_output_matches_documented_expected_output(path):
    check_expected_output(path)


def test_module_lwe_roundtrip_many_seeds():
    import random
    for seed in range(40):
        rng = random.Random(seed)
        pk, sk = l10.keygen(rng)
        msg = [rng.randint(0, 1) for _ in range(l10.N)]
        u, v, _ = l10.encrypt(pk, msg, rng)
        assert l10.decrypt(sk, u, v)[0] == msg

def test_solutions():
    r = S.sol_10_1(10)
    assert r[8] == 0 and r[256] > 0
    assert S.sol_10_2() == (9, 4)
