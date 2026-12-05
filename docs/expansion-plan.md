# Expansion plan: mathematics, LWE, ML-KEM internals, labs

Status: working document for review. Nothing here has been pushed.

## What exists

- `reference/guide/pqc-study-guide.md`: 18-chapter guide, split on `## ` by `build_site.py` into `/guide/NN-slug.html`.
- `docs/glossary.md`: 46 terms, rendered at `/glossary/`.
- `quiz/index.html`: single file, `DOMAINS` (12 chapters) and `Q` (75 multiple-choice items), no dependencies.
- `labs/`: two scripts, rendered at `/labs/`.
- `build_site.py`: Python `markdown` only; HTML is committed because Pages serves the repo as-is.
- No tests existed before this work.

## Architecture decisions

1. **Preserve every existing URL.** The guide is not renumbered. New material lives in new top-level sections: `/paths/`, `/math/`, `/lwe/`, `/kem/`, `/protocols/`, `/labs/NN-name.html`, `/lwe/playground/`.
2. **One generator.** `build_site.py` gains a "book" concept: a folder of numbered Markdown files becomes a sidebar section. The existing single-file guide keeps its splitter. No new dependencies beyond `markdown`.
3. **Sequence diagrams are inline SVG** produced by a small generator in `build_site.py` (no Mermaid, no JS library).
4. **The playground is one vanilla JS file** with no framework and no CDN. Its arithmetic lives in a small pure-function block that Node tests import, and that Python tests cross-check against the Python reference.
5. **One source of truth for the worked example.** `labs/lwe_reference.py` computes the example (A, s, e, q, r, m). Tests assert the numbers printed in the tutorial. A build check fails if the tutorial text and the reference disagree.
6. **Labs are standalone Python files** (standard library only) with objectives, background, expected output and exercises in the module docstring, solutions in `labs/solutions/`, and `pytest` tests in `tests/`. Lab 12 needs `kyber-py` and is skipped by tests when it is absent.
7. **Notation.** Educational LWE uses row vectors (b = sA + e). The pages that bridge to FIPS 203 carry an explicit notation map, because FIPS 203 uses column vectors and its own symbols.
8. **Educational code is labelled** as insecure at the top of every lab and tutorial page.

## Dependencies

Runtime for the site: `markdown`. Labs 1-11: standard library. Lab 12: `kyber-py`. Tests: `pytest`, plus `node` (optional) for the playground math test.

## Phases

1. Technical corrections to the guide (FIPS 203 and 204), verified against the standards text.
2. Math foundations, LWE tutorial, labs 1-8 and tests.
3. Interactive playground.
4. LWE-to-ML-KEM chapters, protocol pages and diagrams, labs 9-12.
5. Two learning paths, glossary and quiz additions, full test and build run, final report.

## Primary sources

- FIPS 203: https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.203.pdf
- FIPS 204: https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.204.pdf
- Regev, "On lattices, learning with errors, random linear codes, and cryptography": https://cims.nyu.edu/~regev/papers/qcrypto.pdf
- RFC 8446 (TLS 1.3): https://www.rfc-editor.org/rfc/rfc8446

## Outcome (for review)

- Phases 1 to 5 are implemented on the local branch `math-expansion`. Nothing has been pushed.
- New sections: `/paths/`, `/math/` (7 pages), `/lwe/` (5 pages and the playground), `/kem/` (6 pages), `/protocols/` (4 pages with SVG sequence diagrams), `/labs/lab01` to `/labs/lab12` and `/labs/solutions.html`.
- Existing URLs are unchanged. `/labs/` and `/glossary/` have new content at the same address.
- Verification: the FIPS 203 and 204 values were read from the standards text. Lab 11 is byte-identical to kyber-py (an independent implementation) for all three parameter sets using the deterministic internal interfaces. It was not checked against NIST ACVP vectors.
