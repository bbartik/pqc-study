# pqc-study

A study guide and quiz for post-quantum cryptography (PQC), written for network engineers and architects. Facts are current to **3 December 2026**. Several items are still moving (FIPS 206 and 207, IETF drafts), so confirm standards status against primary sources before you put anything in a requirement.

## Contents

| Path | What it is |
| --- | --- |
| [`docs/pqc-study-guide.md`](docs/pqc-study-guide.md) | The study guide: 18 chapters from the quantum threat through ML-KEM, ML-DSA, hybrid TLS 1.3, IPsec, SSH, PKI, network impact, policy, migration, pitfalls, labs and cheat sheets |
| [`quiz/index.html`](quiz/index.html) | A single-file quiz with 75 questions, study and exam modes, explanations, and a score by chapter. No build step and no dependencies other than a web font |
| [`labs/tls13_hybrid_demo.py`](labs/tls13_hybrid_demo.py) | Hybrid `X25519MLKEM768` exchange with the correct share and secret order, validation checks and two negative tests |
| [`labs/mlkem_sizes.py`](labs/mlkem_sizes.py) | Prints real ML-KEM key and ciphertext sizes and rough timings |

## Run the labs

```bash
pip install kyber-py cryptography
python3 labs/mlkem_sizes.py
python3 labs/tls13_hybrid_demo.py
```

The labs use a pure-Python ML-KEM implementation for teaching. They are not production code and the timings are not representative.

## Host the quiz on GitHub Pages

1. In the repository, open **Settings > Pages**.
2. Under **Build and deployment**, choose **Deploy from a branch**, branch `main`, folder `/ (root)`.
3. The quiz is then served at `https://<user>.github.io/pqc-study/quiz/`.

## Keeping it current

The guide's status table (chapter 1) and the policy chapter (14) age fastest. When a standard or draft changes, update the guide first, then the matching quiz questions in `quiz/index.html` (each question carries its explanation inline).
