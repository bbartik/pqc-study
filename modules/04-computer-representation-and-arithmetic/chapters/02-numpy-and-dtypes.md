# NumPy, dtypes and the silent overflow

**Why this chapter.** NumPy lets you write polynomial arithmetic in one line and run it fast. It also hides the width rules from the previous chapter. This chapter is about using it without being fooled.

## A polynomial is an array

The polynomial 1 + 2x + 3x³ over n = 4 coefficients is the array `[1, 2, 0, 3]`. Adding two polynomials is adding two arrays, then reducing mod q:

```python
import numpy as np
a = np.array([1480, 1921, 1968], dtype=np.int64)
b = np.array([1677, 2693, 2912], dtype=np.int64)
np.mod(a + b, 3329)       # [3157, 1285, 1551]
```

No loop, and the result matches the pure-Python version.

## Multiplication is a convolution, then a fold

Multiplying two degree-(n−1) polynomials gives 2n − 1 coefficients; that is `np.convolve`. To reduce modulo x^n + 1 use x^n = −1 (module 6): coefficient number k ≥ n moves to k − n **with its sign flipped**.

```python
full = np.convolve(a, b)          # 2n - 1 terms
out = full[:n].copy()
out[:n-1] -= full[n:]             # the sign flip
out %= q
```

[Lab 17](/labs/lab17-numpy-polynomial-arithmetic.html) builds this and checks it against the schoolbook loop from [lab 9](/labs/lab09-polynomial-arithmetic.html), term for term.

## The dtype trap

NumPy integer arrays have a fixed dtype (`int16`, `int32`, `int64`). Operations on integer arrays do **not** raise on overflow; they wrap, as in chapter 1. The same code that is right with `int64` is silently wrong with `int16`:

| dtype | Holds | n = 8 product | n = 256 worst case |
| --- | --- | --- | --- |
| int16 | ±32,767 | wrong | wrong |
| int32 | ±2.1 × 10⁹ | usually fine | wrong (2.84 × 10⁹ needed) |
| int64 | ±9.2 × 10¹⁸ | fine | fine |

The `int32` row is the dangerous one: it passes random tests. Choose the dtype from the bound, and add a test with the all-(q−1) input.

## Why NumPy for learning, and not for shipping

NumPy is a convenient and quick way to see the arithmetic. It is not constant-time: its running time and memory access can depend on values. Production code uses libraries designed and reviewed for that (module 13, planned).

NumPy is added only for modules that need it. Install with `pip install -r requirements.txt` (NumPy plus the test and reference libraries).
