# Matrix transpose and why orientation is only a convention

*Related lab: [Lab 2, matrix and vector operations](/labs/lab02-matrix-vector.html).*

## Transpose

The **transpose** of a matrix flips it across its diagonal: rows become columns. It is written with a superscript T.

A = [[2, 1, 5], [4, 3, 2]] (2 × 3)

Aᵀ = [[2, 4], [1, 3], [5, 2]] (3 × 2)

Rules:

- (Aᵀ)ᵀ = A. Flipping twice undoes the flip.
- Transposing a row vector gives a column vector, and the other way around.
- **(sA)ᵀ = Aᵀ sᵀ.** The order reverses.

## The same numbers, two spellings

Earlier we computed sA = [26, 18, 25] with s as a row vector.

Now use column form. sᵀ is the column [3, 5]. Aᵀ is 3 × 2. Aᵀ·sᵀ is 3 × 1:

- Row 1 of Aᵀ is [2, 4]: 2×3 + 4×5 = 6 + 20 = 26
- Row 2 of Aᵀ is [1, 3]: 1×3 + 3×5 = 3 + 15 = 18
- Row 3 of Aᵀ is [5, 2]: 5×3 + 2×5 = 15 + 10 = 25

The same three numbers, 26, 18 and 25, appear. Only the layout changed.

## Orientation is a convention, not a security feature

Different documents write the same scheme with different conventions:

| Convention | Public key | Where you see it |
| --- | --- | --- |
| Row vectors | b = sA + e | This course, early on: no transposes needed |
| Column vectors | b = As + e or t = As + e | FIPS 203 and most papers |

These are mathematically equivalent. Converting between them uses the transpose rule above. Nothing about security changes: an attacker who can solve one can solve the other by transposing the same public numbers.

**Practical advice.** When you read a paper or a standard, find the first equation and check whether vectors are rows or columns before you read anything else. Half of the "this does not match" confusion in cryptography reading comes from this.

## Notation note for later chapters

This course uses row vectors for the educational LWE. FIPS 203 uses column vectors and a different set of letters. Section "Notation map" in the LWE-to-ML-KEM chapters lists every difference in one table, so you can translate.
