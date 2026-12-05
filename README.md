# pqc-study

A study guide, math course, quiz and labs for post-quantum cryptography (PQC), written for network engineers and architects. Facts are current to **4 December 2026**. Several items are still moving (FIPS 206 and 207, IETF drafts), so confirm standards status against primary sources before you put anything in a requirement.

Live site: **https://pqc.bartiklabs.com** (see `CNAME`).

## Curriculum roadmap

The course is thirteen modules under [`modules/`](modules/). Each has a README (objectives, prerequisites, estimated time, reading order, labs, completion criteria, previous and next links), plus `theory.md`, `worked-examples.md`, `exercises.md`, `references.md`, `labs/` and `tests/`. [`PROGRESS.md`](PROGRESS.md) tracks what is finished.

| # | Module | Status |
| --- | --- | --- |
| 01 | [Mathematical Foundations](modules/01-mathematical-foundations/) | Complete (core); expansion planned |
| 02 | [Classical Cryptography](modules/02-classical-cryptography/) | Planned |
| 03 | [Learning With Errors](modules/03-learning-with-errors/) | Complete (core); expansion planned |
| 04 | [Computer Representation and Arithmetic](modules/04-computer-representation-and-arithmetic/) | Planned |
| 05 | [Lattice Foundations](modules/05-lattice-foundations/) | Partial: introduction written; geometry labs planned |
| 06 | [Polynomial Arithmetic](modules/06-polynomial-arithmetic/) | Complete |
| 07 | [Ring-LWE](modules/07-ring-lwe/) | Partial: comparison chapter written; standalone scheme planned |
| 08 | [Module-LWE](modules/08-module-lwe/) | Complete (toy scheme); expansion planned |
| 09 | [Number Theoretic Transform](modules/09-number-theoretic-transform/) | Partial: chapter written; standalone labs planned |
| 10 | [ML-KEM](modules/10-ml-kem/) | Complete |
| 11 | [Post-Quantum Digital Signatures](modules/11-post-quantum-digital-signatures/) | Complete |
| 12 | [PQC Protocol Integration](modules/12-pqc-protocol-integration/) | Complete |
| 13 | [Cryptographic Security and Implementation](modules/13-cryptographic-security-and-implementation/) | Planned |

Suggested order: 1 to 13 as numbered. Modules 2, 4 and 13 are planned; until they land, go 1, 3, 5, 6, 7, 8, 9, 10, 11, 12. Short routes for network architects and engineers are on the [learning paths](https://pqc.bartiklabs.com/paths/) page.

Teaching rules used throughout: why before how; intuition before notation; small numbers you can check by hand, with intermediate steps shown; one set of variable names; educational code clearly marked as not standardized and not for production.

## What is here

| Path | What it is |
| --- | --- |
| [`docs/paths.md`](docs/paths.md) | Two learning paths: Network Architect and Cryptographic Engineering. `/paths/` |
| [`docs/glossary.md`](docs/glossary.md) | Glossary. `/glossary/` |
| [`modules/`](modules/) | The curriculum: thirteen modules, chapters, labs and tests. The source of truth for the topic books at `/math/`, `/lwe/`, `/kem/`, `/sigs/`, `/protocols/` |
| [`reference/guide/`](reference/guide/) | The 18-chapter guide, from the quantum threat through ML-KEM, ML-DSA, hybrid TLS 1.3, IPsec, SSH, PKI, network impact, policy and migration. Served at `/guide/` |
| [`quiz/index.html`](quiz/index.html) | A single-file quiz with study and exam modes, explanations and a score by chapter |
| [`assets/lwe-playground.js`](assets/lwe-playground.js) | The playground, vanilla JavaScript with no dependencies |
| [`build_site.py`](build_site.py) | Generates the HTML pages from the Markdown and the lab sources |
| [`tests/`](tests/) | pytest suite |
| [`docs/expansion-plan.md`](docs/expansion-plan.md) | Architecture decisions and sources for the math expansion |

**Educational code is insecure.** The LWE tutorial, the playground and every lab are for learning. None of it is constant-time or suitable for protecting real data. Use a maintained, validated library in production.

## Run the labs

```bash
pip install kyber-py cryptography pytest
cd modules/01-mathematical-foundations/labs
python3 lab01_modular_arithmetic.py        # most labs need only the standard library
cd ../../10-ml-kem/labs
python3 lab12_compare_with_reference.py    # needs kyber-py
cd ../../12-pqc-protocol-integration/labs
python3 tls13_hybrid_demo.py               # needs kyber-py and cryptography
```

Each lab's docstring holds its objectives, background, expected output and exercises. `python3 tools/fill_expected.py` rewrites the expected-output blocks from the real output, and the tests fail if they drift.

## Test

```bash
python3 -m pytest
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

The guide's status table (chapter 1) and the policy chapter (14) age fastest. When a standard or draft changes, update `reference/guide/pqc-study-guide.md` first, re-run `build_site.py`, then update the matching quiz questions in `quiz/index.html` (each question carries its explanation inline).
