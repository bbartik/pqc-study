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
