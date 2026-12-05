"""Quiz data integrity and a browser smoke test."""
import functools, http.server, json, pathlib, re, shutil, subprocess, threading
import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
QUIZ = ROOT / "quiz" / "index.html"


def load():
    src = QUIZ.read_text()
    js = src[src.index("var DOMAINS"): src.index("function shuffle")]
    out = subprocess.run(["node", "-e", js + ";console.log(JSON.stringify({DOMAINS:DOMAINS,Q:Q}))"], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


@pytest.mark.skipif(not shutil.which("node"), reason="node not installed")
def test_quiz_data_integrity():
    data = load()
    ids = {d["id"] for d in data["DOMAINS"]}
    seen = set()
    for q in data["Q"]:
        assert q["d"] in ids, q["q"]
        assert len(q["w"]) == 3 and len(set(q["w"])) == 3 and q["c"] not in q["w"], q["q"]
        assert q["e"].strip() and q["q"].strip() and q["c"].strip()
        assert q["q"] not in seen, "duplicate question: " + q["q"]
        seen.add(q["q"])
    for d in ids:
        assert sum(1 for q in data["Q"] if q["d"] == d) >= 4, d
    assert len(data["Q"]) >= 120


@pytest.mark.skipif(not shutil.which("node"), reason="node not installed")
def test_math_answers_are_computed_correctly():
    """Spot-check the calculation questions against Python arithmetic."""
    qs = {q["q"]: q for q in load()["Q"]}
    assert qs["What is -50 mod 32?"]["c"] == str((-50) % 32)
    assert qs["Compute the dot product [3, 5] . [2, 4]."]["c"] == str(3 * 2 + 5 * 4)
    assert qs["What is the inverse of 5 modulo 32?"]["c"] == str(pow(5, -1, 32))
    assert qs["What does wrap_signed(200, 8) give, the value 200 stored in an 8-bit two's complement integer?"]["c"] == str(((200 + 128) % 256) - 128)
    assert qs["Using the extended Euclidean algorithm, what is the inverse of 17 modulo 3329?"]["c"] == str(pow(17, -1, 3329))
    assert qs["In the RSA example p = 61, q = 53, e = 17, what is the private exponent d?"]["c"] == str(pow(17, -1, 60 * 52))
    assert qs["In the Diffie-Hellman example with p = 23, g = 5, Alice's secret 6 and Bob's secret 15, what shared value do both reach?"]["c"] == str(pow(pow(5, 6, 23), 15, 23))
    assert qs["How many signed bits are needed for the worst-case 256-term sum of products of coefficients up to 3328?"]["c"] == str((256 * 3328 ** 2).bit_length() + 1)
    assert qs["How many bytes does ByteEncode12 use for one 256-coefficient ML-KEM polynomial?"]["c"] == str(256 * 12 // 8)
    assert (3329 - 1) % 256 == 0 and (3329 - 1) % 512 != 0
    lwe = [q for q in qs.values() if q["d"] == "lwe" and q["q"].startswith("In the worked example")][0]
    assert lwe["c"] == "[27, 17, 27]"


def test_quiz_in_browser():
    sync_api = pytest.importorskip("playwright.sync_api")
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    handler.log_message = lambda *a, **k: None
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        with sync_api.sync_playwright() as p:
            try:
                br = p.chromium.launch()
            except Exception as exc:
                pytest.skip(f"chromium unavailable: {exc}")
            pg = br.new_page()
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.route("**/fonts.g*", lambda r: r.abort())
            pg.goto(f"http://127.0.0.1:{srv.server_port}/quiz/index.html")
            assert "questions in the selected chapters" in pg.inner_text("#pool-note")
            assert pg.locator("#chips label, #chips button, #chips input").count() >= 15
            assert pg.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
            assert errs == []
            br.close()
    finally:
        srv.shutdown()
