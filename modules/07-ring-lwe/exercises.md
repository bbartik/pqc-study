# Exercises: Ring-LWE

Taken from the lab docstrings, so each exercise names the lab and code you change. Attempt each before reading the chapters' answers.

## Lab 29: A toy Ring-LWE encryption, and the matrix hidden inside a ring element

1. The residual noise grows like B^2 (it is a sum of products of noise terms). Predict the B at which it reaches q/4 = 832
   and compare with the failure table.
2. Recompute the negacyclic matrix for n = 4 by hand for a = 1 + 2x + 3x^2 + 4x^3 and check it against negacyclic_matrix.
3. How many coefficients does a Ring-LWE public key have for n = 256 compared with unstructured LWE of the same dimension?
