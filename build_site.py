#!/usr/bin/env python3
"""Build the static site.

Sources
  docs/pqc-study-guide.md        18-chapter guide, split on '## ' into /guide/
  docs/<book>/NN-slug.md         numbered pages for /math/, /lwe/, /kem/, /protocols/
  docs/paths.md                  learning paths, /paths/
  docs/glossary.md               /glossary/
  labs/labNN_*.py                one page per lab at /labs/labNN-slug.html
  labs/solutions/*.py            /labs/solutions.html
Markdown extension: a fenced block tagged `seq` becomes an inline-SVG sequence diagram
(see seq_svg). Run: pip install markdown ; python3 build_site.py
Outputs are committed because Pages serves the repo as-is."""
import html, pathlib, re, textwrap, markdown

ROOT = pathlib.Path(__file__).parent
SITE = "PQC Study"
REPO = "https://github.com/bbartik/pqc-study"
NAV = [("home", "/", "Home"), ("paths", "/paths/", "Paths"), ("math", "/math/", "Math"), ("lwe", "/lwe/", "LWE"),
       ("kem", "/kem/", "ML-KEM"), ("sigs", "/sigs/", "Signatures"), ("protocols", "/protocols/", "Protocols"), ("guide", "/guide/", "Guide"),
       ("quiz", "/quiz/", "Quiz"), ("glossary", "/glossary/", "Glossary"), ("labs", "/labs/", "Labs")]
BOOKS = [  # key, docs dir, title, lede
    ("math", "math", "Mathematical foundations",
     "The arithmetic behind lattice cryptography, for an experienced network engineer with limited formal math: modular arithmetic, vectors and matrices, linear systems, polynomials, rings and lattices."),
    ("lwe", "lwe", "Learning With Errors, step by step",
     "A complete worked example of a toy Regev-style encryption with every intermediate number shown. Educational and insecure; not ML-KEM."),
    ("kem", "kem", "From LWE to ML-KEM",
     "How the toy scheme grows into the algorithms in FIPS 203: rings, modules, the NTT, noise and compression, hashing, the Fujisaki-Okamoto transform and implicit rejection."),
    ("sigs", "sigs", "Signatures: SIS, ML-DSA, SLH-DSA, FN-DSA and HQC",
     "The signature side of the story: Short Integer Solution, Fiat-Shamir with aborts, ML-DSA (FIPS 204), hash-based SLH-DSA (FIPS 205), the pending FN-DSA and HQC, and a map of which hard problem sits under each algorithm."),
    ("protocols", "protocols", "Protocol integration",
     "Where the KEM sits in TLS 1.3, hybrid X25519MLKEM768, IKEv2 and SSH, with sequence diagrams of what each side generates, sends and computes."),
]


def page(title, body, nav_active="", desc=""):
    nav = "".join(f'<a href="{h}"{" aria-current=page" if k == nav_active else ""}>{t}</a>' for k, h, t in NAV)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc or 'Post-quantum cryptography study guide, quiz and labs for network engineers.')}">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&display=swap">
<link rel="stylesheet" href="/assets/site.css">
</head><body>
<header class="top"><div class="wrap bar"><a class="brand" href="/">{SITE}</a><nav>{nav}</nav></div></header>
{body}
<footer><div class="wrap">Facts current to 4 December 2026. Confirm standards status against primary sources. <a href="{REPO}">Source on GitHub</a></div></footer>
</body></html>"""


# ---------- sequence diagrams ----------
def seq_svg(src):
    """Tiny sequence-diagram renderer.
    Line 1:  participants: A | B | C
    then:    A -> B: text        (arrow, may point left)
             A: text             (a note box over A, for local computation)
             A, B: text          (a note box spanning two participants)
             ---- text           (a divider with a label)"""
    lines = [l.rstrip() for l in src.strip().splitlines() if l.strip()]
    parts = [p.strip() for p in lines[0].split(":", 1)[1].split("|")]
    colw, left, rowh, top = 270, 20, 0, 50
    xs = {p: left + colw // 2 + i * colw for i, p in enumerate(parts)}
    width = left * 2 + colw * len(parts)

    def wrap(t, n):
        return textwrap.wrap(t, n) or [""]
    rows, y = [], top
    for l in lines[1:]:
        if l.startswith("----"):
            rows.append(("div", l[4:].strip(), y)); y += 34
        elif "->" in l.split(":", 1)[0]:
            a, rest = l.split("->", 1)
            b, text = rest.split(":", 1)
            a, b, text = a.strip(), b.strip(), text.strip()
            n = wrap(text, 44)
            rows.append(("arrow", (a, b, n), y)); y += 22 + 16 * len(n)
        else:
            who, text = l.split(":", 1)
            names = [w.strip() for w in who.split(",")]
            span = abs(xs[names[-1]] - xs[names[0]]) + 220 if len(names) > 1 else 240
            n = wrap(text.strip(), max(24, span // 7))
            rows.append(("note", (names, n, span), y)); y += 22 + 16 * len(n)
    height = y + 20
    o = [f'<svg class="seq" viewBox="0 0 {width} {height}" role="img" xmlns="http://www.w3.org/2000/svg" font-family="inherit" font-size="13">',
         '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>']
    for p in parts:
        o.append(f'<rect x="{xs[p]-80}" y="8" width="160" height="28" rx="6" class="s-box"/><text x="{xs[p]}" y="27" text-anchor="middle" font-weight="600">{html.escape(p)}</text>')
        o.append(f'<line x1="{xs[p]}" y1="36" x2="{xs[p]}" y2="{height-8}" class="s-life"/>')
    for kind, data, yy in rows:
        if kind == "div":
            o.append(f'<line x1="{left}" y1="{yy+10}" x2="{width-left}" y2="{yy+10}" class="s-div"/><text x="{width//2}" y="{yy+14}" text-anchor="middle" class="s-lab">{html.escape(data)}</text>')
        elif kind == "arrow":
            a, b, n = data
            x1, x2 = xs[a], xs[b]
            ya = yy + 16 * len(n) + 4
            tx = (x1 + x2) // 2
            for i, t in enumerate(n):
                o.append(f'<text x="{tx}" y="{yy+12+16*i}" text-anchor="middle">{html.escape(t)}</text>')
            o.append(f'<line x1="{x1}" y1="{ya}" x2="{x2}" y2="{ya}" stroke="currentColor" stroke-width="1.6" marker-end="url(#ah)"/>')
        else:
            names, n, span = data
            cx = (xs[names[0]] + xs[names[-1]]) // 2
            h = 14 + 16 * len(n)
            o.append(f'<rect x="{cx-span//2}" y="{yy}" width="{span}" height="{h}" rx="6" class="s-note"/>')
            for i, t in enumerate(n):
                o.append(f'<text x="{cx}" y="{yy+17+16*i}" text-anchor="middle">{html.escape(t)}</text>')
    o.append("</svg>")
    return "".join(o)


md = markdown.Markdown(extensions=["tables", "fenced_code", "toc", "sane_lists"],
                       extension_configs={"toc": {"toc_depth": "2-3"}})


def render(text):
    seqs = []

    def grab(m):
        seqs.append(seq_svg(m.group(1)))
        return f"\n\n@@SEQ{len(seqs)-1}@@\n\n"
    text = re.sub(r"(?s)```seq\n(.*?)```", grab, text)
    md.reset()
    out = md.convert(text)
    for i, svg in enumerate(seqs):
        out = out.replace(f"<p>@@SEQ{i}@@</p>", f'<div class="seqwrap">{svg}</div>')
    return out


def clean(dirpath, patterns=("*.html",)):
    dirpath.mkdir(exist_ok=True)
    for pat in patterns:
        for old in dirpath.glob(pat):
            old.unlink()


def sidebar(items, cur, prefix, head_href, head_label):
    li = "".join(f'<li><a href="{prefix}{it["slug"]}.html"{" aria-current=page" if it["slug"]==cur else ""}><span>{it["n"]}</span>{html.escape(it["title"])}</a></li>' for it in items)
    return f'<aside class="side"><a class="side-h" href="{head_href}">{html.escape(head_label)}</a><ol>{li}</ol></aside>'


def prevnext(items, k, prefix, last_href, last_label):
    prev = items[k - 1] if k else None
    nxt = items[k + 1] if k + 1 < len(items) else None
    a = f'<a class="pn" href="{prefix}{prev["slug"]}.html"><small>Previous</small>{html.escape(prev["title"])}</a>' if prev else "<span></span>"
    b = (f'<a class="pn r" href="{prefix}{nxt["slug"]}.html"><small>Next</small>{html.escape(nxt["title"])}</a>' if nxt
         else f'<a class="pn r" href="{last_href}"><small>Next</small>{last_label}</a>')
    return f'<div class="pnrow">{a}{b}</div>'


def render_section(key, items, prefix, index_title, index_html, nav_key):
    """Write index.html and one page per item for a sidebar section."""
    base = ROOT / prefix.strip("/")
    for k, it in enumerate(items):
        pn = prevnext(items, k, prefix, prefix, "Back to the section index")
        body = (f'<div class="wrap layout">{sidebar(items, it["slug"], prefix, prefix, index_title)}'
                f'<main class="prose"><p class="kicker">{html.escape(index_title)} · {it["n"]} of {len(items)}</p>'
                f'{render(it["body"])}{pn}</main></div>')
        (base / f'{it["slug"]}.html').write_text(page(f'{it["title"]} | {SITE}', body, nav_key))
    (base / "index.html").write_text(page(f"{index_title} | {SITE}", index_html, nav_key))


def cards(items, prefix):
    return "".join(f'<li><a href="{prefix}{c["slug"]}.html"><b>{c["n"]}</b><span>{html.escape(c["title"])}</span></a></li>' for c in items)


# ---------- guide (single file split on '## ') ----------
SRC = (ROOT / "docs/pqc-study-guide.md").read_text()
parts = re.split(r"(?m)^## ", SRC)
intro, chapters = parts[0], parts[1:]
chs = []
for i, c in enumerate(chapters, 1):
    head, _, rest = c.partition("\n")
    title = re.sub(r"^\d+\.\s*", "", head.strip())
    slug = f"{i:02d}-" + re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:48].strip("-")
    chs.append(dict(n=i, title=title, body=f"# {title}\n" + rest, slug=slug))
clean(ROOT / "guide")
for k, c in enumerate(chs):
    pn = prevnext(chs, k, "/guide/", "/quiz/", "Take the quiz")
    body = (f'<div class="wrap layout">{sidebar(chs, c["slug"], "/guide/", "/guide/", "All chapters")}'
            f'<main class="prose"><p class="kicker">Chapter {c["n"]} of {len(chs)}</p>{render(c["body"])}{pn}</main></div>')
    (ROOT / "guide" / f'{c["slug"]}.html').write_text(page(f'{c["n"]}. {c["title"]} | {SITE}', body, "guide"))
intro_html = render(re.sub(r"(?m)^# .*\n", "", intro))
body = (f'<div class="wrap"><main class="prose wide"><p class="kicker">Study guide</p>'
        f'<h1>The Ultimate Post-Quantum Cryptography Study Guide</h1>{intro_html}<ol class="toc">{cards(chs, "/guide/")}</ol></main></div>')
(ROOT / "guide/index.html").write_text(page(f"Guide | {SITE}", body, "guide"))

# ---------- books ----------
counts = {"guide": len(chs)}
for key, d, title, lede in BOOKS:
    src_dir = ROOT / "docs" / d
    items = []
    for f in sorted(src_dir.glob("[0-9][0-9]-*.md")):
        text = f.read_text()
        h1 = re.match(r"# (.*)\n", text)
        items.append(dict(n=int(f.name[:2]), title=h1.group(1).strip(), slug=f.stem, body=text))
    counts[key] = len(items)
    out = ROOT / key
    clean(out)  # only top-level *.html; subfolders such as lwe/playground/ are untouched
    idx = (f'<div class="wrap"><main class="prose wide"><p class="kicker">Learning path</p><h1>{html.escape(title)}</h1>'
           f'<p class="lede">{html.escape(lede)}</p>' +
           ('<p><a class="btn" href="/lwe/playground/">Open the interactive playground</a></p>' if key == "lwe" else "") +
           f'<ol class="toc">{cards(items, f"/{key}/")}</ol></main></div>')
    render_section(key, items, f"/{key}/", title, idx, key)

# ---------- playground (fragment + shared JS) ----------
(ROOT / "lwe/playground").mkdir(parents=True, exist_ok=True)
(ROOT / "lwe/playground/index.html").write_text(page(f"LWE playground | {SITE}", (ROOT / "docs/playground.html").read_text(), "lwe",
    "Interactive Learning With Errors playground: edit the matrix, secret, error and modulus and see every calculation."))

# ---------- paths ----------
(ROOT / "paths").mkdir(exist_ok=True)
pp = ROOT / "docs/paths.md"
if pp.exists():
    body = f'<div class="wrap"><main class="prose wide">{render(pp.read_text())}</main></div>'
    (ROOT / "paths/index.html").write_text(page(f"Learning paths | {SITE}", body, "paths"))

# ---------- glossary ----------
(ROOT / "glossary").mkdir(exist_ok=True)
gl = render((ROOT / "docs/glossary.md").read_text())
body = f'''<div class="wrap"><main class="prose wide"><p class="kicker">Reference</p><h1>Glossary</h1>
<p>Plain-language definitions for the terms used across the guide and quiz. Start with <b>KEM</b>, <b>Shor</b> and <b>hybrid</b>.</p>
<input id="gq" type="search" placeholder="Filter terms" aria-label="Filter glossary terms" class="gq"><div id="gl">{gl}</div>
<script>var q=document.getElementById("gq");q.addEventListener("input",function(){{var v=q.value.toLowerCase();document.querySelectorAll("#gl li").forEach(function(li){{li.hidden=v&&li.textContent.toLowerCase().indexOf(v)<0}})}});</script>
</main></div>'''
(ROOT / "glossary/index.html").write_text(page(f"Glossary | {SITE}", body, "glossary"))

# ---------- labs ----------
LABDIR = ROOT / "labs"
SECTIONS = ["Learning objectives", "Mathematical background", "Expected output", "Exercises"]


def parse_lab(path):
    src = path.read_text()
    doc = re.match(r'(?s)"""(.*?)"""', src).group(1)
    code = src[src.index('"""', 3) + 3:].lstrip("\n")
    pieces = re.split(r"(?m)^(" + "|".join(SECTIONS) + r")\n", doc)
    head = pieces[0].strip().splitlines()
    sec = {pieces[i]: textwrap.dedent(pieces[i + 1]).strip("\n") for i in range(1, len(pieces) - 1, 2)}
    title = re.sub(r"\.$", "", head[0])
    notice = " ".join(l.strip() for l in head[1:] if l.strip())
    return title, notice, sec, code


labs = []
for f in sorted(LABDIR.glob("lab[0-9][0-9]_*.py")):
    slug = f.stem.replace("_", "-")
    labs.append(dict(path=f, slug=slug, n=int(f.stem[3:5]), parsed=parse_lab(f), file=f.name))
for old in LABDIR.glob("lab*.html"):
    old.unlink()
for k, lab in enumerate(labs):
    title, notice, sec, code = lab["parsed"]
    items = [dict(n=l["n"], slug=l["slug"], title=l["parsed"][0].split(":", 1)[1].strip()) for l in labs]
    expected = html.escape(sec.get("Expected output", ""))
    body = (f'<div class="wrap layout">{sidebar(items, lab["slug"], "/labs/", "/labs/", "All labs")}<main class="prose">'
            f'<p class="kicker">Lab {lab["n"]} of {len(labs)}</p><h1>{html.escape(title.split(":",1)[1].strip())}</h1>'
            f'<div class="warn">{html.escape(notice)}</div>'
            f'<h2>Learning objectives</h2>{render(sec.get("Learning objectives",""))}'
            f'<h2>Mathematical background</h2>{render(sec.get("Mathematical background",""))}'
            f'<h2>Run it</h2><pre><code>cd labs\npython3 {lab["file"]}</code></pre>'
            f'<h2>Expected output</h2><pre><code>{expected}</code></pre>'
            f'<h2>Code</h2><pre><code>{html.escape(code)}</code></pre>'
            f'<h2>Exercises</h2>{render(sec.get("Exercises",""))}'
            f'<p><a href="/labs/solutions.html">Solutions</a> · <a href="{REPO}/blob/main/labs/{lab["file"]}">Source on GitHub</a></p>'
            f'{prevnext(items, k, "/labs/", "/labs/solutions.html", "Solutions")}</main></div>')
    (LABDIR / f'{lab["slug"]}.html').write_text(page(f'{title} | {SITE}', body, "labs"))

sol = "".join(f'<h2>{p.name}</h2><pre><code>{html.escape(p.read_text())}</code></pre>' for p in sorted((LABDIR / "solutions").glob("solutions_*.py")))
(LABDIR / "solutions.html").write_text(page(f"Lab solutions | {SITE}", f'<div class="wrap"><main class="prose wide"><p class="kicker">Labs</p><h1>Solutions</h1><p>Try each exercise first. Each function returns its answer and is covered by the test suite.</p>{sol}</main></div>', "labs"))

older = ""
for f, blurb in [("tls13_hybrid_demo.py", "Hybrid X25519MLKEM768 exchange with the correct share and secret order, validation checks and two negative tests."),
                 ("mlkem_sizes.py", "Real ML-KEM-512/768/1024 key, ciphertext and secret sizes with rough timings.")]:
    older += (f'<section class="lab"><h2>{f}</h2><p>{blurb} <a href="{REPO}/blob/main/labs/{f}">View on GitHub</a></p>'
              f'<pre><code>{html.escape((LABDIR / f).read_text())}</code></pre></section>')
lab_cards = "".join(f'<li><a href="/labs/{l["slug"]}.html"><b>{l["n"]}</b><span>{html.escape(l["parsed"][0].split(":",1)[1].strip())}</span></a></li>' for l in labs)
body = f'''<div class="wrap"><main class="prose wide"><p class="kicker">Hands-on</p><h1>Labs</h1>
<p>{len(labs)} progressive labs. Labs 1 to 12 take you from modular arithmetic to an ML-KEM implementation checked against a standards-compliant one; labs 13 to 15 cover SIS, a toy lattice signature and hash-based signatures. Every lab uses only the Python standard library except lab 12, which needs <code>kyber-py</code>. All educational implementations are insecure and are never for production use.</p>
<ol class="toc">{lab_cards}</ol>
<p><a href="/labs/solutions.html">Solutions</a> · <a href="{REPO}/tree/main/labs">All lab files on GitHub</a></p>
<pre><code>pip install kyber-py cryptography pytest
python3 -m pytest tests</code></pre>
<h2>Protocol demos</h2>{older}</main></div>'''
(LABDIR / "index.html").write_text(page(f"Labs | {SITE}", body, "labs"))

# ---------- home ----------
quiz_src = (ROOT / "quiz/index.html").read_text()
nq = len(re.findall(r"(?m)^\{ d: ", quiz_src))
nd = len(re.findall(r'(?m)^\s*\{ id: "', quiz_src))
body = f'''<div class="wrap"><section class="hero"><p class="kicker">For network engineers and architects</p>
<h1>Post-quantum cryptography, from the math to the packet.</h1>
<p class="lede">An {len(chs)}-chapter guide, a math and Learning With Errors course with an interactive playground, {len(labs)} Python labs and a {nq}-question quiz. Covers ML-KEM, ML-DSA, SLH-DSA, hybrid TLS 1.3, IPsec, SSH, PKI and migration planning.</p>
<div class="cta"><a class="btn" href="/paths/">Choose a learning path</a><a class="btn alt" href="/lwe/playground/">Try the LWE playground</a></div></section>
<section class="grid3">
<a class="card" href="/paths/"><h2>Learning paths</h2><p>Network Architect: protocols, deployment and migration. Cryptographic Engineering: math, algorithms, implementation and cryptanalysis.</p></a>
<a class="card" href="/math/"><h2>Math foundations</h2><p>Modular arithmetic, matrices, Gaussian elimination, polynomial rings and lattices, for readers with limited formal math.</p></a>
<a class="card" href="/lwe/"><h2>LWE, step by step</h2><p>A toy encryption with every number shown, plus an interactive playground with circle, matrix and noise visualizations.</p></a>
<a class="card" href="/kem/"><h2>From LWE to ML-KEM</h2><p>Rings, modules, the NTT, compression, SHAKE, the Fujisaki-Okamoto transform and implicit rejection, mapped to FIPS 203.</p></a>
<a class="card" href="/protocols/"><h2>Protocols</h2><p>TLS 1.3, hybrid X25519MLKEM768, IKEv2 and SSH with sequence diagrams.</p></a>
<a class="card" href="/guide/"><h2>Guide</h2><p>Quantum threat, KEMs vs signatures, ML-KEM, ML-DSA, hash-based signatures, hybrids, PKI, policy deadlines and a migration playbook.</p></a>
<a class="card" href="/quiz/"><h2>Quiz</h2><p>{nq} questions across {nd} domains, with study and exam modes, explanations and a score by chapter.</p></a>
<a class="card" href="/labs/"><h2>Labs</h2><p>{len(labs)} progressive labs plus the hybrid TLS demo. Each has objectives, expected output, exercises, solutions and tests.</p></a>
<a class="card" href="/glossary/"><h2>Glossary</h2><p>Plain-language definitions of KEM, Shor, hybrid, ML-KEM and the rest of the vocabulary.</p></a>
</section>
<section class="facts"><h2>Numbers worth remembering</h2><dl>
<div><dt>1,216 B</dt><dd>X25519MLKEM768 client key share</dd></div>
<div><dt>1,120 B</dt><dd>server key share</dd></div>
<div><dt>0x11EC</dt><dd>TLS named group code point</dd></div>
<div><dt>2030 / 2035</dt><dd>NIST deprecate / disallow classical public-key</dd></div></dl></section></div>'''
(ROOT / "index.html").write_text(page(f"{SITE} | Post-quantum cryptography for network engineers", body, "home"))
(ROOT / ".nojekyll").write_text("")
print("built", counts, "labs", len(labs), "quiz", nq)
