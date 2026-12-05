#!/usr/bin/env python3
"""Run each lab and write its real stdout into the 'Expected output' block of its docstring.
Tests compare lab output to that block, so the docs cannot drift from the code.
Usage: python3 tools/fill_expected.py [modules/*/labs/labNN_*.py ...]"""
import pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAT = re.compile(r"(Expected output\n)(.*?)(\n\nExercises)", re.S)

def run(path):  # runs from the lab's own directory
    out = subprocess.run([sys.executable, path.name], cwd=path.parent, capture_output=True, text=True, check=True).stdout
    return "\n".join(("  " + l).rstrip() for l in out.rstrip("\n").split("\n"))

def main(files):
    for p in files:
        p = pathlib.Path(p).resolve()
        src = p.read_text()
        new, n = PAT.subn(lambda m: m.group(1) + run(p) + m.group(3), src, count=1)
        assert n == 1, f"no Expected output block in {p.name}"
        p.write_text(new)
        print("filled", p.name)

if __name__ == "__main__":
    main(sys.argv[1:] or sorted(ROOT.glob("modules/*/labs/lab[0-9][0-9]_*.py")))
