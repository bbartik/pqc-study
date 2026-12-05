# Vectors, matrices and dot products

*Related lab: [Lab 2, matrix and vector operations](/labs/lab02-matrix-vector.html).*

## Vectors

A **vector** is an ordered list of numbers. Its **dimension** is how many numbers it holds.

- s = [3, 5] has dimension 2.
- e = [1, −1, 2] has dimension 3.

In this course a vector written as a list is a **row vector** unless stated otherwise. A **column vector** is the same list stacked vertically, for example r = [1, 0, 1] written as a column of three entries.

## The dot product

Multiply matching entries, then add:

[3, 5] · [2, 4] = 3×2 + 5×4 = 6 + 20 = **26**.

Both vectors must have the same dimension. A dot product always returns a single number.

Network-engineer picture: a dot product is a weighted sum. If you have per-link latencies and hop counts, multiplying and adding is exactly this.

## Matrices

A **matrix** is a grid of numbers. An a × b matrix has a rows and b columns.

A = [[2, 1, 5], [4, 3, 2]] has 2 rows and 3 columns, so it is 2 × 3:

```
      col1 col2 col3
row1:   2    1    5
row2:   4    3    2
```

The entry in row i, column j is written A[i][j]. Here A[1][3] = 5 (row 1, column 3).

## Matrix times matrix

To multiply an a × b matrix by a b × c matrix, the **inner dimensions must match** (both b). The result is a × c. Entry (i, j) of the result is the dot product of row i of the left matrix with column j of the right matrix.

The shape rule in one line: **(a × b) · (b × c) → (a × c)**. The b's cancel.

### Worked example: a row vector times a matrix

s = [3, 5] is 1 × 2. A is 2 × 3. The inner dimensions match (2 and 2), so s·A is 1 × 3:

- Column 1 of A is [2, 4]: 3×2 + 5×4 = 6 + 20 = **26**
- Column 2 of A is [1, 3]: 3×1 + 5×3 = 3 + 15 = **18**
- Column 3 of A is [5, 2]: 3×5 + 5×2 = 15 + 10 = **25**

So sA = [26, 18, 25].

### Worked example: a matrix times a column vector

A is 2 × 3 and r = [1, 0, 1] as a column (3 × 1). The inner dimensions match (3 and 3), so A·r is 2 × 1:

- Row 1 of A is [2, 1, 5]: 2×1 + 1×0 + 5×1 = 2 + 0 + 5 = **7**
- Row 2 of A is [4, 3, 2]: 4×1 + 3×0 + 2×1 = 4 + 0 + 2 = **6**

So Ar = [7, 6].

### When it fails

A (2 × 3) times A (2 × 3): inner dimensions are 3 and 2. They differ, so the product does not exist. Always check shapes first. The labs and the playground do this for you and show an error.

## Why this is the right tool

Everything in LWE is a few dot products and matrix products. A matrix is just many dot products at once.
