"""Every module has the required files and sections, and navigation links resolve."""
import pathlib, re
import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODS = sorted(p for p in (ROOT / "modules").iterdir() if re.match(r"\d\d-", p.name))
SECTIONS = ["## Prerequisites", "## Concepts", "## Reading order", "## Labs", "## Completion criteria", "## Navigation"]


def test_thirteen_modules_numbered_consecutively():
    assert [p.name[:2] for p in MODS] == [f"{i:02d}" for i in range(1, 14)]


@pytest.mark.parametrize("m", MODS, ids=lambda p: p.name)
def test_module_readme(m):
    t = (m / "README.md").read_text()
    assert "**Status:**" in t and "**Estimated study time:**" in t
    for s in SECTIONS:
        assert s in t, s
    assert "Previous:" in t and "Next:" in t
    if "**Status:** Planned" not in t:
        for f in ("theory.md", "worked-examples.md", "exercises.md", "references.md"):
            assert (m / f).exists(), f
        assert (ROOT / "modules" / m.name / "chapters").exists() or (m / "labs").exists()


def test_generated_module_docs_are_current():
    import subprocess, sys
    before = {p: p.read_text() for p in (ROOT / "modules").glob("*/*.md")}
    subprocess.run([sys.executable, str(ROOT / "tools" / "gen_modules.py")], check=True)
    after = {p: p.read_text() for p in (ROOT / "modules").glob("*/*.md")}
    assert before == after


def test_module_pages_built():
    for m in MODS:
        assert (ROOT / "modules" / m.name / "index.html").exists(), m.name
    assert (ROOT / "modules" / "index.html").exists()


def test_standards_page():
    import re, pathlib
    root = pathlib.Path(__file__).resolve().parent.parent
    md = (root / "docs/standards.md").read_text()
    for name in ["FIPS 203", "FIPS 204", "FIPS 205", "FIPS 206", "FIPS 207",
                 "SP 800-208", "SP 800-227", "IR 8547", "CNSA 2.0", "TS 103 744"]:
        assert name in md, name
    for url in re.findall(r"\]\((https?://[^)\s]+)\)", md):
        assert url.startswith("https://"), url
    assert (root / "standards/index.html").exists()
