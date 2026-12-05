# Theory: Ring-LWE

The chapters, in order, with their opening idea. Intuition comes first in each chapter, notation second.

## [Standard LWE, Ring-LWE and Module-LWE](/kem/01-standard-ring-module-lwe.html)

All three variants hide a secret behind noisy linear equations:

## [A Ring-LWE scheme in one polynomial](/modules/07-ring-lwe/ch-02-a-ring-lwe-scheme.html)

In plain LWE the public key contains an n × n matrix A, which is n² numbers. In Ring-LWE the matrix is replaced by a single polynomial a in R_q = Z_q[x]/(xⁿ + 1), which is n numbers. The equation keeps its shape:
