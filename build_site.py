#!/usr/bin/env python3
"""Build the static site from docs/pqc-study-guide.md and labs/*.py.
Run: pip install markdown ; python3 build_site.py
Outputs index.html, guide/*.html, labs/index.html (commit them; Pages serves the repo as-is)."""
import html, re, pathlib, markdown

ROOT = pathlib.Path(__file__).parent
SRC = (ROOT / "docs/pqc-study-guide.md").read_text()
SITE = "PQC Study"
REPO = "https://github.com/bbartik/pqc-study"

def page(title, body, nav_active="", desc=""):
    nav = "".join(
        f'<a href="{h}"{" aria-current=page" if k == nav_active else ""}>{t}</a>'
        for k, h, t in [("home", "/", "Home"), ("guide", "/guide/", "Guide"),
                        ("quiz", "/quiz/", "Quiz"), ("glossary", "/glossary/", "Glossary"), ("labs", "/labs/", "Labs")])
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
<footer><div class="wrap">Facts current to 3 December 2026. Confirm standards status against primary sources. <a href="{REPO}">Source on GitHub</a></div></footer>
</body></html>"""

md = markdown.Markdown(extensions=["tables", "fenced_code", "toc", "sane_lists"],
                       extension_configs={"toc": {"toc_depth": "2-3"}})
def render(text):
    md.reset(); return md.convert(text)

# split guide
parts = re.split(r"(?m)^## ", SRC)
intro, chapters = parts[0], parts[1:]
chs = []
for i, c in enumerate(chapters, 1):
    head, _, rest = c.partition("\n")
    title = re.sub(r"^\d+\.\s*", "", head.strip())
    chs.append(dict(n=i, title=title, body=rest, slug=f"{i:02d}-" + re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:48].strip("-")))

(ROOT / "guide").mkdir(exist_ok=True)
for old in (ROOT / "guide").glob("*.html"): old.unlink()

def sidebar(cur=None):
    li = "".join(f'<li><a href="/guide/{c["slug"]}.html"{" aria-current=page" if c["n"]==cur else ""}><span>{c["n"]}</span>{html.escape(c["title"])}</a></li>' for c in chs)
    return f'<aside class="side"><a class="side-h" href="/guide/">All chapters</a><ol>{li}</ol></aside>'

for k, c in enumerate(chs):
    prev = chs[k-1] if k else None
    nxt = chs[k+1] if k+1 < len(chs) else None
    pn = "".join([
        f'<a class="pn" href="/guide/{prev["slug"]}.html"><small>Previous</small>{prev["n"]}. {html.escape(prev["title"])}</a>' if prev else "<span></span>",
        f'<a class="pn r" href="/guide/{nxt["slug"]}.html"><small>Next</small>{nxt["n"]}. {html.escape(nxt["title"])}</a>' if nxt else '<a class="pn r" href="/quiz/"><small>Done reading?</small>Take the quiz</a>'])
    body = f'<div class="wrap layout">{sidebar(c["n"])}<main class="prose"><p class="kicker">Chapter {c["n"]} of {len(chs)}</p><h1>{html.escape(c["title"])}</h1>{render(c["body"])}<div class="pnrow">{pn}</div></main></div>'
    (ROOT / "guide" / f'{c["slug"]}.html').write_text(page(f'{c["n"]}. {c["title"]} | {SITE}', body, "guide"))

intro_html = render(re.sub(r"(?m)^# .*\n", "", intro))
cards = "".join(f'<li><a href="/guide/{c["slug"]}.html"><b>{c["n"]}</b><span>{html.escape(c["title"])}</span></a></li>' for c in chs)
body = f'<div class="wrap"><main class="prose wide"><p class="kicker">Study guide</p><h1>The Ultimate Post-Quantum Cryptography Study Guide</h1>{intro_html}<ol class="toc">{cards}</ol></main></div>'
(ROOT / "guide/index.html").write_text(page(f"Guide | {SITE}", body, "guide"))

# labs
labs = []
for f, blurb in [("tls13_hybrid_demo.py", "Hybrid X25519MLKEM768 exchange with the correct share and secret order, validation checks and two negative tests."),
                 ("mlkem_sizes.py", "Real ML-KEM-512/768/1024 key, ciphertext and secret sizes with rough timings.")]:
    code = html.escape((ROOT / "labs" / f).read_text())
    labs.append(f'<section class="lab"><h2>{f}</h2><p>{blurb} <a href="{REPO}/blob/main/labs/{f}">View on GitHub</a></p><pre><code>{code}</code></pre></section>')
body = f'''<div class="wrap"><main class="prose wide"><p class="kicker">Hands-on</p><h1>Labs</h1>
<p>Pure-Python ML-KEM for teaching. Not production code, and timings are not representative.</p>
<pre><code>pip install kyber-py cryptography
python3 labs/mlkem_sizes.py
python3 labs/tls13_hybrid_demo.py</code></pre>{"".join(labs)}</main></div>'''
(ROOT / "labs/index.html").write_text(page(f"Labs | {SITE}", body, "labs"))

# glossary
(ROOT / "glossary").mkdir(exist_ok=True)
gl = render((ROOT / "docs/glossary.md").read_text())
body = f'''<div class="wrap"><main class="prose wide"><p class="kicker">Reference</p><h1>Glossary</h1>
<p>Plain-language definitions for the terms used across the guide and quiz. Start with <b>KEM</b>, <b>Shor</b> and <b>hybrid</b>.</p>
<input id="gq" type="search" placeholder="Filter terms" aria-label="Filter glossary terms" class="gq"><div id="gl">{gl}</div>
<script>var q=document.getElementById("gq");q.addEventListener("input",function(){{var v=q.value.toLowerCase();document.querySelectorAll("#gl li").forEach(function(li){{li.hidden=v&&li.textContent.toLowerCase().indexOf(v)<0}})}});</script>
</main></div>'''
(ROOT / "glossary/index.html").write_text(page(f"Glossary | {SITE}", body, "glossary"))

# home
body = f'''<div class="wrap"><section class="hero"><p class="kicker">For network engineers and architects</p>
<h1>Post-quantum cryptography, from the threat to the packet.</h1>
<p class="lede">An {len(chs)}-chapter guide, a 75-question quiz and runnable labs covering ML-KEM, ML-DSA, SLH-DSA, hybrid TLS 1.3, IPsec, SSH, PKI and migration planning.</p>
<div class="cta"><a class="btn" href="/guide/">Start the guide</a><a class="btn alt" href="/quiz/">Take the quiz</a></div></section>
<section class="grid3">
<a class="card" href="/guide/"><h2>Guide</h2><p>Quantum threat, KEMs vs signatures, lattices, ML-KEM, ML-DSA, hash-based signatures, hybrids, TLS, IPsec, PKI, policy deadlines and a migration playbook.</p></a>
<a class="card" href="/quiz/"><h2>Quiz</h2><p>75 questions across 12 chapters. Study mode with explanations, exam mode, score by chapter, retry what you missed.</p></a>
<a class="card" href="/glossary/"><h2>Glossary</h2><p>Plain-language definitions of KEM, Shor, hybrid, ML-KEM and the rest of the vocabulary.</p></a>
<a class="card" href="/labs/"><h2>Labs</h2><p>Run a hybrid X25519MLKEM768 handshake and measure real ML-KEM sizes. See the bytes that change your MTU math.</p></a>
</section>
<section class="facts"><h2>Numbers worth remembering</h2><dl>
<div><dt>1,216 B</dt><dd>X25519MLKEM768 client key share</dd></div>
<div><dt>1,120 B</dt><dd>server key share</dd></div>
<div><dt>0x11EC</dt><dd>TLS named group code point</dd></div>
<div><dt>2030 / 2035</dt><dd>NIST deprecate / disallow classical public-key</dd></div></dl></section></div>'''
(ROOT / "index.html").write_text(page(f"{SITE} | Post-quantum cryptography for network engineers", body, "home"))
(ROOT / ".nojekyll").write_text("")
print("built", len(chs), "chapters")
