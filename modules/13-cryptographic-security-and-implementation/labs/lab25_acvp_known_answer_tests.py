"""Lab 25: Known-answer tests against NIST ACVP vectors, and ML-KEM input validation.

EDUCATIONAL ONLY. Standard library only; reuses the lab 11 ML-KEM written from FIPS 203. Not for production.
Run: python3 lab25_acvp_known_answer_tests.py

Learning objectives
  * Run official known-answer tests (KATs): fixed inputs with outputs fixed by the standard.
  * See that passing KATs is strong evidence of conformance, and what it does not show.
  * Run the negative tests: a modified ciphertext must return the implicit-rejection key, not an error.
  * Implement the FIPS 203 encapsulation-key and decapsulation-key checks and use them to reject bad keys.

Mathematical background
  A known-answer test gives deterministic inputs, here the seeds d, z and the message m that
  the standard normally draws from a random generator, and the expected outputs. An
  implementation that reproduces every output byte for byte is computing the same function as
  the standard. NIST publishes ML-KEM vectors in its ACVP-Server repository
  (https://github.com/usnistgov/ACVP-Server); module 13 data/ holds a subset, recorded with the
  source commit, extracted by tools/extract_acvp.py.
  Key checks (FIPS 203, section 7): an encapsulation key must have length 384k + 32 and every
  12-bit coefficient must be below q, tested by ByteEncode12(ByteDecode12(x)) == x. A decapsulation key
  must have length 768k + 96, contain an encapsulation key that passes its check, and carry the correct
  hash H(ek) at the position the standard defines.
  Passing ACVP vectors with this educational code does NOT make it validated or safe: this
  implementation is not constant-time, and formal validation (CAVP and CMVP) is a process run
  on a specific implementation by accredited labs.

Expected output
  source: https://github.com/usnistgov/ACVP-Server
  commit: c719d09ba78c58c8a2083f0967c23fafb2e088bc
  keyGen                 15/15 match
  encapsulation          15/15 match
  decapsulation          30/30 match
  encapsulationKeyCheck  30/30 match
  decapsulationKeyCheck  30/30 match
  15 decapsulation vectors have a modified ciphertext; reason: modified ciphertext
  a modified ciphertext still returns a 32-byte key (no error): True

Exercises
  1. Flip one bit in a ciphertext from the decapsulation vectors. Does decaps_internal raise an error? What does it return, and why?
  2. Change one coefficient of an encapsulation key to 3329 or larger. Which check rejects it?
  3. Pick a failing key-check vector and explain from its 'reason' field which rule it breaks.
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "10-ml-kem" / "labs"))
import lab11_mlkem_internals as mk  # noqa: E402

DATA = pathlib.Path(__file__).resolve().parents[1] / "data" / "acvp_ml_kem.json"
Q = mk.Q


def load():
    return json.loads(DATA.read_text())


def unpack12_raw(data: bytes):
    """ByteDecode12 WITHOUT reduction mod q, so values >= q stay visible."""
    out = []
    for i in range(0, len(data), 3):
        x = int.from_bytes(data[i:i + 3], "little")
        out += [x & 0xFFF, x >> 12]
    return out


def ek_check(ek: bytes, name: str) -> bool:
    """FIPS 203 encapsulation-key check: type check (length) and modulus check."""
    k = mk.PARAMS[name][0]
    if len(ek) != 384 * k + 32:
        return False
    t = ek[:384 * k]
    return all(c < Q for c in unpack12_raw(t))


def dk_check(dk: bytes, name: str) -> bool:
    """FIPS 203 decapsulation-key check: length, embedded ek check, and the stored hash H(ek)."""
    k = mk.PARAMS[name][0]
    if len(dk) != 768 * k + 96:
        return False
    ek = dk[384 * k:768 * k + 32]
    return ek_check(ek, name) and mk.H(ek) == dk[768 * k + 32:768 * k + 64]


def run_all(data=None):
    """Return {category: (passed, total)}."""
    data = data or load()
    res = {}
    h = bytes.fromhex
    ok = 0
    for t in data["keyGen"]:
        ek, dk = mk.keygen_internal(h(t["d"]), h(t["z"]), t["set"])
        ok += ek == h(t["ek"]) and dk == h(t["dk"])
    res["keyGen"] = (ok, len(data["keyGen"]))
    ok = 0
    for t in data["encapsulation"]:
        K, c = mk.encaps_internal(h(t["ek"]), h(t["m"]), t["set"])
        ok += K == h(t["k"]) and c == h(t["c"])
    res["encapsulation"] = (ok, len(data["encapsulation"]))
    ok = 0
    for t in data["decapsulation"]:
        # for 'modified ciphertext' vectors the expected k is the implicit-rejection key
        ok += mk.decaps_internal(h(t["dk"]), h(t["c"]), t["set"]) == h(t["k"])
    res["decapsulation"] = (ok, len(data["decapsulation"]))
    ok = 0
    for t in data["encapsulationKeyCheck"]:
        ok += ek_check(h(t["ek"]), t["set"]) == (t["testPassed"] is True)
    res["encapsulationKeyCheck"] = (ok, len(data["encapsulationKeyCheck"]))
    ok = 0
    for t in data["decapsulationKeyCheck"]:
        ok += dk_check(h(t["dk"]), t["set"]) == (t["testPassed"] is True)
    res["decapsulationKeyCheck"] = (ok, len(data["decapsulationKeyCheck"]))
    return res


def main() -> None:
    data = load()
    print("source:", data["source"])
    print("commit:", data["commit"])
    for name, (ok, total) in run_all(data).items():
        print(f"{name:<22} {ok}/{total} match")
    rejected = [t for t in data["decapsulation"] if t["testPassed"] is False]
    print(f"{len(rejected)} decapsulation vectors have a modified ciphertext; reason: {rejected[0]['reason']}")
    t = rejected[0]
    h = bytes.fromhex
    print("a modified ciphertext still returns a 32-byte key (no error):", len(mk.decaps_internal(h(t["dk"]), h(t["c"]), t["set"])) == 32)


if __name__ == "__main__":
    main()
