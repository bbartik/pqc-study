"""Make every module's labs importable for the tests (labs import each other by file name)."""
import pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tests"))
for labs in sorted((ROOT / "modules").glob("*/labs")):
    sys.path.insert(0, str(labs))
