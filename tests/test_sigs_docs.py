"""Check the numbers quoted in modules/11-.../chapters/ against computation."""
import pathlib, re
from itertools import product
import lab14_toy_lattice_signature as l14
import lab15_hash_based_signatures as l15

DOCS = pathlib.Path(__file__).resolve().parent.parent / "modules" / "11-post-quantum-digital-signatures" / "chapters"


def text(name):
    return (DOCS / name).read_text()


def test_sis_worked_example():
    A = [[3, 9, 8, 2, 5], [9, 7, 10, 9, 1]]
    sols = [z for z in product((-1, 0, 1), repeat=5)
            if any(z) and all(sum(a * x for a, x in zip(r, z)) % 11 == 0 for r in A)]
    assert sorted(sols) == [(-1, 0, 1, 0, -1), (1, 0, -1, 0, 1)]
    assert "z = (−1, 0, 1, 0, −1)" in text("01-sis.md")


def test_scalar_fiat_shamir_example():
    q, a, s, e = 97, 45, 3, -1
    t = (a * s + e) % q
    assert t == 37
    y, c = 20, 1
    w = a * y % q
    z = y + c * s
    assert (w, z) == (27, 23)
    assert (a * z - c * t) % q == 28 == (w - c * e) % q
    doc = text("02-fiat-shamir-aborts.md")
    for needle in ("t = 45·3 − 1 = 134 mod 97 = 37", "w = 45·20 mod 97 = 900 mod 97 = 27", "998 mod 97 = 28"):
        assert needle in doc


def test_mldsa_sizes_from_formulas():
    q = 8380417
    sets = {  # k, l, eta, gamma1 bits, omega, lambda
        "44": (4, 4, 2, 17, 80, 128), "65": (6, 5, 4, 19, 55, 192), "87": (8, 7, 2, 19, 75, 256)}
    want = {"44": (1312, 2560, 2420), "65": (1952, 4032, 3309), "87": (2592, 4896, 4627)}
    for name, (k, l, eta, g1, omega, lam) in sets.items():
        pk = 32 + 32 * k * 10
        sk = 32 + 32 + 64 + 32 * ((k + l) * (2 * eta).bit_length() + 13 * k)
        sig = lam // 4 + 32 * l * (1 + g1) + omega + k
        assert (pk, sk, sig) == want[name]
    doc = text("03-ml-dsa.md")
    for n in ("1,312 B", "1,952 B", "2,592 B", "2,560 B", "4,032 B", "4,896 B", "2,420 B", "3,309 B", "4,627 B"):
        assert n in doc
    assert q == (1 << 23) - (1 << 13) + 1 and q % 512 == 1 and pow(1753, 256, q) == q - 1


def test_slh_dsa_table_matches_formula():
    doc = text("04-slh-dsa.md")
    for name, (n, h, d, a, k) in l15.SLH_PARAMS.items():
        pk, sig = l15.sizes(name)
        row = re.search(rf"\| {name[-4:]} \|.*", doc).group(0)
        assert f"{sig:,} B" in row and f"| {pk} B |" in row and f"| {n} | {h} | {d} | {h // d} | {a} | {k} |" in row
    assert 16 + 14 * 13 * 16 + (63 + 7 * 35) * 16 == 7856


def test_hqc_toy_example():
    n = 7
    def mul(a, b):
        r = [0] * n
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                r[(i + j) % n] ^= x & y
        return r
    h, y, x0 = [1, 1, 0, 1, 0, 0, 0], [1, 0, 0, 0, 0, 1, 0], [0, 1, 0, 0, 1, 0, 0]
    hy = mul(h, y)
    assert hy == [1, 0, 0, 1, 0, 1, 1]
    s = [a ^ b for a, b in zip(x0, hy)]
    assert s == [1, 1, 0, 1, 1, 1, 1]
    # decryption identity: v + u*y = codeword + x0*r2 + r1*y + e
    r1, r2, e, cw = [1, 0, 0, 0, 0, 0, 1], [0, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 0, 1, 0], [1, 0, 1, 1, 0, 0, 1]
    u = [a ^ b for a, b in zip(r1, mul(h, r2))]
    v = [a ^ b ^ c for a, b, c in zip(cw, mul(s, r2), e)]
    lhs = [a ^ b for a, b in zip(v, mul(u, y))]
    rhs = [a ^ b ^ c ^ d for a, b, c, d in zip(cw, mul(x0, r2), mul(r1, y), e)]
    assert lhs == rhs


def test_rejection_numbers_quoted_in_chapter():
    doc = text("02-fiat-shamir-aborts.md")
    assert f"{l14.predicted_attempts(256, 4, 4, 78, l14.GAMMA1, l14.GAMMA2):.2f}" == "4.30" and "4.30" in doc
    assert f"{l14.predicted_attempts(l14.N, l14.K, l14.L, l14.BETA, 250, l14.GAMMA2):.2f}" == "3.96" and "3.96" in doc
    assert f"{l14.predicted_attempts(l14.N, l14.K, l14.L, l14.BETA, l14.GAMMA1, l14.GAMMA2):.2f}" == "1.01" and "1.01" in doc


def test_size_map_table():
    doc = text("07-the-whole-map.md")
    assert "7,856 B" in doc and f"{l15.sizes('SLH-DSA-128f')[1]:,} B" in doc


def _md(root):
    return list((root / "docs").rglob("*.md")) + list((root / "modules").rglob("*.md"))


def test_every_rfc_cited_in_docs_is_in_the_rfc_map():
    """Any RFC mentioned anywhere in the docs must appear in the RFC map, so none is cited without a status."""
    root = DOCS.parents[2]
    mapped = set(re.findall(r"RFC (\d{4,5})", (root / "modules" / "12-pqc-protocol-integration" / "chapters" / "05-rfc-map.md").read_text()))
    cited = set()
    for f in _md(root):
        if f.name in ("expansion-plan.md",):
            continue
        cited |= set(re.findall(r"RFC (\d{4,5})", f.read_text()))
    assert cited <= mapped, sorted(cited - mapped)


def test_rfc_map_has_no_stale_draft_for_published_rfcs():
    stale = ("draft-ietf-tls-ecdhe-mlkem",)
    for f in _md(DOCS.parents[2]):
        if f.name in ("expansion-plan.md", "05-rfc-map.md", "pqc-study-guide.md"):
            continue
        text = f.read_text()
        for s in stale:
            assert s not in text, (f.name, s)
