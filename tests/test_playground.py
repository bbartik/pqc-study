"""Playground tests: (1) the JS arithmetic must agree with the Python reference on many
random inputs; (2) a browser smoke test drives the real page. Both skip if node or
playwright is missing."""
import json, pathlib, random, shutil, subprocess, threading, http.server, functools
import pytest
import lwe_edu as L

ROOT = pathlib.Path(__file__).resolve().parent.parent
JS = ROOT / "assets" / "lwe-playground.js"


@pytest.mark.skipif(not shutil.which("node"), reason="node not installed")
def test_js_matches_python_reference():
    rnd = random.Random(7)
    cases = []
    for _ in range(300):
        n, m = rnd.randint(1, 4), rnd.randint(1, 6)
        q = rnd.choice([4, 8, 16, 32, 64, 3328])
        cases.append(dict(A=[[rnd.randint(-9, 9) for _ in range(m)] for _ in range(n)], s=[rnd.randint(-9, 9) for _ in range(n)],
                          e=[rnd.randint(-5, 5) for _ in range(m)], r=[rnd.randint(0, 2) for _ in range(m)], q=q, m=rnd.randint(0, 1)))
    expected = []
    for c in cases:
        t = L.trace(c["A"], c["s"], c["e"], c["q"], c["r"], c["m"])
        expected.append(dict(sA=t["sA"], b=t["b"], u=t["u"], v=t["v"], su=t["su"], d=t["d"], noise=t["noise"], bit=t["bit"]))
    script = ("const L=require(%r);const cases=JSON.parse(require('fs').readFileSync(0,'utf8'));"
              "console.log(JSON.stringify(cases.map(c=>{const t=L.trace(c);return {sA:t.sA,b:t.b,u:t.u,v:t.v,su:t.su,d:t.d,noise:t.noise,bit:t.bit};})))" % str(JS))
    out = subprocess.run(["node", "-e", script], input=json.dumps(cases), capture_output=True, text=True, check=True).stdout
    got = json.loads(out)
    for c, g, e in zip(cases, got, expected):
        # JS decode ties: both break ties to 0, so the two implementations must agree exactly
        assert g == e, (c, g, e)


@pytest.mark.skipif(not shutil.which("node"), reason="node not installed")
def test_js_validation():
    script = ("const L=require(%r);const D=L.DEFAULTS;"
              "console.log(JSON.stringify([L.validate(D),L.validate({...D,q:31}).length,L.validate({...D,e:[1]}).length,L.validate({...D,m:2}).length,L.validate({...D,s:[1.5,2]}).length]))" % str(JS))
    out = json.loads(subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True).stdout)
    assert out == [[], 1, 1, 1, 1]


def _serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    handler.log_message = lambda *a, **k: None
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def test_playground_in_browser():
    sync_api = pytest.importorskip("playwright.sync_api")
    srv = _serve()
    try:
        with sync_api.sync_playwright() as p:
            try:
                br = p.chromium.launch()
            except Exception as exc:  # no browser installed
                pytest.skip(f"chromium unavailable: {exc}")
            pg = br.new_page()
            errors = []
            pg.on("pageerror", lambda e: errors.append(str(e)))
            pg.route("**/fonts.g*", lambda r: r.abort())
            pg.goto(f"http://127.0.0.1:{srv.server_port}/lwe/playground/index.html")
            assert "decrypted bit 1" in pg.inner_text("#summary")
            assert "[27, 17, 27]" in pg.inner_text("#calc")
            # failure preset
            pg.click("[data-preset=fail]")
            assert "Decryption failure" in pg.inner_text("#summary")
            # reset
            pg.click("#reset")
            assert "Correct." in pg.inner_text("#summary")
            # invalid modulus
            pg.fill("#in-q", "31")
            assert pg.is_visible("#errs") and "even" in pg.inner_text("#errs")
            # wrong dimensions
            pg.fill("#in-q", "32"); pg.fill("#in-e", "1, 2")
            assert "e needs 3 entries" in pg.inner_text("#errs")
            pg.click("#reset")
            assert not pg.is_visible("#errs")
            # matrix view toggle
            pg.click("#viz-matrix .seg button:nth-child(2)")
            assert "row 1" in pg.inner_text("#viz-matrix").lower()
            assert pg.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
            assert errors == []
            br.close()
    finally:
        srv.shutdown()
