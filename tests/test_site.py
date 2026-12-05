"""Site-level checks: links resolve, old URLs survive, committed HTML matches the sources,
and the tutorial text agrees with the reference code."""
import hashlib, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
OLD_GUIDE_PAGES = """01-read-this-first-scope-and-status-december-2026 02-the-quantum-threat 03-foundations-kems-signatures-and-security-categor
04-lattices-without-the-phd 05-ml-kem-fips-203-in-depth 06-ml-dsa-fips-204-in-depth 07-hash-based-signatures-slh-dsa-lms-and-xmss
08-pending-and-backup-algorithms-fn-dsa-and-hqc 09-hybrid-and-composite-designs 10-tls-1-3-with-pqc 11-ipsec-ssh-and-other-protocols
12-pki-and-certificates 13-network-engineering-impact 14-policy-and-timelines 15-migration-playbook 16-implementation-pitfalls-and-attacks
17-hands-on-labs 18-cheat-sheets-glossary-and-sources""".split()


def generated():
    out = []
    for d in ("guide", "math", "lwe", "kem", "sigs", "protocols", "labs", "glossary", "paths"):
        out += sorted((ROOT / d).rglob("*.html"))
    out += [ROOT / "index.html", ROOT / "quiz" / "index.html"]
    return out


def digest():
    h = hashlib.sha256()
    for f in generated():
        h.update(f.read_bytes())
    return h.hexdigest()


def test_committed_html_matches_sources():
    before = digest()
    subprocess.run([sys.executable, "build_site.py"], cwd=ROOT, check=True, capture_output=True)
    assert digest() == before, "run python3 build_site.py and commit the result"


def test_internal_links_resolve():
    bad = []
    for f in generated():
        for href in re.findall(r'href="(/[^"#?]*)', f.read_text()):
            target = ROOT / href.lstrip("/")
            if target.is_dir():
                target = target / "index.html"
            if not target.exists():
                bad.append((f.relative_to(ROOT).as_posix(), href))
    assert not bad, bad[:10]


def test_script_and_css_assets_exist():
    for f in generated():
        for src in re.findall(r'(?:src|href)="(/assets/[^"]+)"', f.read_text()):
            assert (ROOT / src.lstrip("/")).exists(), (f, src)


def test_old_guide_urls_preserved():
    for slug in OLD_GUIDE_PAGES:
        assert (ROOT / "guide" / f"{slug}.html").exists(), slug


def test_every_lab_has_a_page_and_solution():
    labs = sorted(ROOT.glob("modules/*/labs/lab[0-9][0-9]_*.py"))
    for f in labs:
        page = ROOT / "labs" / (f.stem.replace("_", "-") + ".html")
        assert page.exists(), page
    assert len(labs) >= 15
    assert (ROOT / "labs" / "solutions.html").exists()


def test_tutorial_numbers_match_reference():
    sys.path.insert(0, str(ROOT / "modules" / "03-learning-with-errors" / "labs"))
    import lwe_edu as L
    t = L.trace(L.DEFAULT_A, L.DEFAULT_S, L.DEFAULT_E, L.DEFAULT_Q, L.DEFAULT_R, L.DEFAULT_M)
    text = {n: (ROOT / "modules" / "03-learning-with-errors" / "chapters" / n).read_text() for n in ("02-key-generation.md", "03-encryption.md", "04-decryption.md", "05-noise-and-failure.md")}
    kg, en, de = text["02-key-generation.md"], text["03-encryption.md"], text["04-decryption.md"]
    for s in ("[26, 18, 25]", "[27, 17, 27]"):
        assert s in kg
    assert "[7, 6]" in en and f"= {t['br']}" in en.replace("**", "") and "70 mod 32" in en and f"**{t['v']}**" in en
    assert f"= **{t['su']}**" in de and f"**{t['d']}**" in de and f"**{t['noise']}**" in de.replace("e·r = 1×1 + (−1)×0 + 2×1 = ", "")
    assert "q/4 = 8" in text["05-noise-and-failure.md"]
