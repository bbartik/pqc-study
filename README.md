# pqc-study

A study guide, math course, quiz and labs for post-quantum cryptography (PQC), written for network engineers and architects. Facts are current to **4 December 2026**. Several items are still moving (FIPS 206 and 207, IETF drafts), so confirm standards status against primary sources before you put anything in a requirement.

Live site: **https://pqc.bartiklabs.com** (see `CNAME`).

## What is here

| Path | What it is |
| --- | --- |
| [`docs/pqc-study-guide.md`](docs/pqc-study-guide.md) | The 18-chapter guide, from the quantum threat through ML-KEM, ML-DSA, hybrid TLS 1.3, IPsec, SSH, PKI, network impact, policy and migration. Served at `/guide/` |
| [`docs/math/`](docs/math/) | Mathematical foundations: modular arithmetic, vectors and matrices, transposes, Gaussian elimination, polynomials, polynomial rings, lattices. `/math/` |
| [`docs/lwe/`](docs/lwe/) | Learning With Errors, step by step, with one worked example. `/lwe/`, and the interactive playground at `/lwe/playground/` |
| [`docs/kem/`](docs/kem/) | From LWE to ML-KEM: Ring and Module LWE, the ring x^256 + 1, the NTT, parameters, noise and compression, SHAKE, the FO transform, implicit rejection, and a notation map to FIPS 203. `/kem/` |
| [`docs/sigs/`](docs/sigs/) | Signatures: SIS, Fiat-Shamir with aborts, ML-DSA (FIPS 204), SLH-DSA (FIPS 205), FN-DSA and HQC (conceptual, standards pending), and a map of the hard problem under each algorithm. `/sigs/` |
| [`docs/protocols/`](docs/protocols/) | TLS 1.3 hybrid X25519MLKEM768, IKEv2, SSH, key derivation, forward secrecy and authentication, with sequence diagrams. `/protocols/` |
| [`docs/paths.md`](docs/paths.md) | Two learning paths: Network Architect and Cryptographic Engineering. `/paths/` |
| [`docs/glossary.md`](docs/glossary.md) | Glossary. `/glossary/` |
| [`labs/`](labs/) | Fifteen progressive labs plus two protocol demos. Each has objectives, background, expected output, exercises. Solutions in [`labs/solutions/`](labs/solutions/) |
| [`quiz/index.html`](quiz/index.html) | A single-file quiz with study and exam modes, explanations and a score by chapter |
| [`assets/lwe-playground.js`](assets/lwe-playground.js) | The playground, vanilla JavaScript with no dependencies |
| [`build_site.py`](build_site.py) | Generates the HTML pages from the Markdown and the lab sources |
| [`tests/`](tests/) | pytest suite |
| [`docs/expansion-plan.md`](docs/expansion-plan.md) | Architecture decisions and sources for the math expansion |

**Educational code is insecure.** The LWE tutorial, the playground and every lab are for learning. None of it is constant-time or suitable for protecting real data. Use a maintained, validated library in production.

## Run the labs

```bash
pip install kyber-py cryptography pytest
cd labs
python3 lab01_modular_arithmetic.py        # labs 1 to 11 and 13 to 15 need only the standard library
python3 lab11_mlkem_internals.py
python3 lab12_compare_with_reference.py    # needs kyber-py
python3 tls13_hybrid_demo.py               # needs kyber-py and cryptography
```

Each lab's docstring holds its objectives, background, expected output and exercises. `python3 tools/fill_expected.py` rewrites the expected-output blocks from the real output, and the tests fail if they drift.

## Test

```bash
python3 -m pytest tests
```

The suite checks the lab outputs and exercise solutions, the worked LWE numbers, ML-KEM (lab 11) against an independent implementation, the playground's JavaScript against the Python reference, the quiz data, a headless-browser run of the playground and quiz, link integrity, and that the committed HTML matches the sources. Browser and Node tests skip themselves if `playwright` or `node` is missing.

## Build the site

The HTML is generated and committed, because GitHub Pages serves the repository as-is:

```bash
pip install markdown
python3 build_site.py
```

After you edit any Markdown, lab docstring, or the quiz counts, rebuild and commit. `tests/test_site.py` fails if the committed HTML is out of date.

Pages is configured to serve `main` from the repository root.

## Keeping it current

The guide's status table (chapter 1) and the policy chapter (14) age fastest. When a standard or draft changes, update `docs/pqc-study-guide.md` first, re-run `build_site.py`, then update the matching quiz questions in `quiz/index.html` (each question carries its explanation inline).
