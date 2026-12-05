# Theory: Cryptographic Security and Implementation

The chapters, in order, with their opening idea. Intuition comes first in each chapter, notation second.

## [Lattice reduction and attacks on LWE](/modules/13-cryptographic-security-and-implementation/ch-01-lattice-reduction-and-attacks.html)

A lattice has many bases (module 5). A good basis has short, nearly perpendicular vectors, and closest-vector questions become easy. A bad basis of the same lattice hides the structure. **Lattice reduction** turns a bad basis into a better one.

## [Side channels and constant-time code](/modules/13-cryptographic-security-and-implementation/ch-02-side-channels-and-constant-time.html)

A safecracker listens to the dial. A wrong digit clicks at a different moment than a right one, so she opens the safe one digit at a time. A naive byte comparison does the same: it stops at the first wrong byte, so its running time reveals how many leading bytes were right.

## [Randomness, reuse and misuse](/modules/13-cryptographic-security-and-implementation/ch-03-randomness-and-misuse.html)

[Lab 25](/labs/lab25-acvp-known-answer-tests.html) shows the first two directly: the NIST vectors fix d, z and m, and the code reproduces the published output exactly. The point of a known-answer test is that the output is a pure function of its inputs. In a real run those inputs must come from a cryptographically secu

## [Known-answer tests and validation](/modules/13-cryptographic-security-and-implementation/ch-04-known-answer-tests-and-validation.html)

A **known-answer test (KAT)** fixes the inputs, including the random values the standard would normally draw, and checks every output byte against a published value. If a single bit of the algorithm is wrong (an off-by-one in the NTT, a wrong rounding in compression, a hashing order), almost every test fails.
