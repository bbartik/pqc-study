# Progress

Curriculum restructure to thirteen modules. Status as of 4 December 2026.

| Module | README | Chapters | Labs | Exercises | Notes |
| --- | --- | --- | --- | --- | --- |
| 01 Mathematical Foundations | done | 5 | 1 to 3, 26 | from labs | Primes, inverses, fast exponentiation added |
| 02 Classical Cryptography | done | 4 | 19 to 22 | from labs | DH, RSA, toy elliptic curve, order finding (classical simulation only) |
| 03 Learning With Errors | done | 6 | 4 to 8, 27 | from labs | LPN and PAM4 noise-margin analogy added |
| 04 Computer Representation and Arithmetic | done | 4 | 16 to 18 | from labs | NumPy added; `requirements.txt` |
| 05 Lattice Foundations | done | 2 | 28 | from labs | Good and bad bases, Babai rounding, Gauss reduction |
| 06 Polynomial Arithmetic | done | 3 | 9 | from labs | |
| 07 Ring-LWE | done | 2 | 29 | from labs | Toy Ring-LWE scheme and negacyclic matrix |
| 08 Module-LWE | done | none (see 07, 10) | 10 | from labs | |
| 09 Number Theoretic Transform | done | 2 | 30 | from labs | NTT from scratch; which primes allow a complete transform |
| 10 ML-KEM | done | 3 | 11, 12 | from labs | Checked against kyber-py. NIST ACVP vectors planned for module 13 |
| 11 Post-Quantum Digital Signatures | done | 7 | 13 to 15 | from labs | FIPS 206 and 207 not final |
| 12 PQC Protocol Integration | done | 5 | demo script | none | |
| 13 Cryptographic Security and Implementation | done | 4 | 23 to 25 | from labs | LLL attack on toy LWE, timing leak, 120 NIST ACVP ML-KEM vectors pass against lab 11 |

Lab numbering: existing labs keep `lab01` to `lab15` so URLs stay stable. New labs continue the global numbering (`lab16` onward) so URLs, tooling and the labs sidebar stay uniform; each lab's module is shown on its page.

Learning paths now follow the module order. The quiz has 218 questions; three domains map to modules 2, 4 and 13 and the rest map to the guide chapters and modules 1, 3, 5, 7 and 9 by topic. References are limited to sources that were checked.
