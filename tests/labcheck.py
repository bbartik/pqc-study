"""Shared helpers for per-module lab tests."""
import pathlib, re, subprocess, sys

try:
    import kyber_py  # noqa: F401
    HAVE_REF = True
except ImportError:
    HAVE_REF = False


def check_expected_output(path):
    """Run a lab and compare its stdout with the 'Expected output' block in its docstring."""
    path = pathlib.Path(path)
    src = path.read_text()
    block = re.search(r"Expected output\n(.*?)\n\nExercises", src, re.S).group(1)
    out = subprocess.run([sys.executable, path.name], cwd=path.parent, capture_output=True, text=True, check=True).stdout
    got = "\n".join(("  " + l).rstrip() for l in out.rstrip("\n").split("\n"))
    assert got == block
