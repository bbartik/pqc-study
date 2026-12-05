"""Lab 2: Vectors, matrices, dot products and transposes.

EDUCATIONAL ONLY. Standard library only.

Learning objectives
  * Compute dot products and matrix products by hand and in code.
  * Check dimensions before multiplying: (a x b) * (b x c) -> (a x c).
  * Transpose a matrix and see that (sA)^T = A^T s^T.
  * Understand that row versus column vectors is a convention, not security.

Mathematical background
  A vector is a list of numbers. The dot product multiplies matching entries and
  adds them. A matrix times a vector is a list of dot products, one per row.
  With ROW vectors we write s*A; with COLUMN vectors the same numbers appear as
  A^T * s^T. Both describe the same linear map, so choosing one over the other
  changes nothing about security. FIPS 203 uses column vectors; this course
  starts with row vectors so that b = sA + e needs no transpose.

Expected output
  A shape: (2, 3)  s shape: (1, 2)
  s*A = [26, 18, 25]
  A^T = [[2, 4], [1, 3], [5, 2]]
  A^T * s^T = [26, 18, 25] (same numbers, column form)
  dot([3,5],[2,4]) = 26
  error: shape mismatch: 2x3 times 2x3

Exercises
  1. Multiply a 3x2 matrix by a 2x4 matrix. What shape results?
  2. Show that transposing twice returns the original matrix.
  3. Why can you not multiply a 2x3 matrix by a 2x3 matrix?
"""


def dot(a, b):
    if len(a) != len(b):
        raise ValueError(f"cannot dot lengths {len(a)} and {len(b)}")
    return sum(x * y for x, y in zip(a, b))


def shape(M):
    return (len(M), len(M[0]))


def transpose(M):
    return [list(col) for col in zip(*M)]


def matmul(A, B):
    (a, b), (b2, c) = shape(A), shape(B)
    if b != b2:
        raise ValueError(f"shape mismatch: {a}x{b} times {b2}x{c}")
    Bt = transpose(B)
    return [[dot(row, col) for col in Bt] for row in A]


def main() -> None:
    A = [[2, 1, 5], [4, 3, 2]]
    s = [[3, 5]]                     # 1x2 row vector
    print("A shape:", shape(A), " s shape:", shape(s))
    sA = matmul(s, A)
    print("s*A =", sA[0])
    At = transpose(A)
    print("A^T =", At)
    sT = transpose(s)               # 2x1 column vector
    print("A^T * s^T =", [row[0] for row in matmul(At, sT)], "(same numbers, column form)")
    print("dot([3,5],[2,4]) =", dot([3, 5], [2, 4]))
    try:
        matmul(A, A)
    except ValueError as err:
        print("error:", err)


if __name__ == "__main__":
    main()
