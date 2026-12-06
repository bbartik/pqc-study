# Why rings? From a big matrix to one polynomial

**Why this chapter.** The next chapters talk about polynomials, a "ring" and the strange rule x^n = −1 as if they were obviously needed. They are not obvious. This chapter explains the problem they solve, using only what Learning With Errors (LWE) already gave you. Read it before the polynomial chapters.

## Quick recap of what LWE needs

Plain LWE hides a secret vector s behind a public matrix A:

b = A·s + e (all arithmetic mod q, e is a small error)

A is a grid of random numbers. Each row of A, together with the matching entry of b, is one noisy equation about s. To make the problem hard you need many equations and a long secret. Both A and every multiplication A·s grow with the square of that length.

## The problem: the matrix is huge and slow

Count the numbers. If the secret has n entries and you publish n equations, A has n × n entries, and computing A·s takes n × n multiplications.

| n | Numbers in A | Multiplications for A·s |
| --- | --- | --- |
| 4 (tutorial size) | 16 | 16 |
| 256 | 65,536 | 65,536 |
| 768 | 589,824 | 589,824 |

At tutorial size this is nothing. At sizes where the problem is actually hard, you are storing or regenerating hundreds of thousands of random numbers and doing that many multiplications, many times per handshake. (Real plain-LWE designs reduce the storage by expanding A from a short seed, but the multiplication cost remains, and the other parts of the key stay large. FrodoKEM, a plain-LWE KEM, has public keys of about 9.6 KB against 800 bytes for the smallest ML-KEM.)

So the question is: **can we get many equations out of far fewer random numbers, and multiply faster?**

## The idea: rows that are not independent

In a random A, every row is new. Suppose instead each row is the previous row shifted one place to the right, with the last entry wrapping around to the front. Then you only need to store the first row. With n = 4 and first row [1, 2, 0, 3]:

```
| 1  2  0  3 |
| 3  1  2  0 |
| 0  3  1  2 |
| 2  0  3  1 |
```

Four numbers describe the whole 4 × 4 matrix. For n = 256, 256 numbers describe 65,536 entries. That is the entire saving, and it is the central trade of this course: **we give the matrix a pattern**. The price is that the equations are no longer fully independent, which is a stronger assumption about hardness (Module 7 discusses it).

## Where does a shifting pattern come from?

Is there a familiar operation whose matrix has this shifting shape? Yes: **multiplying two polynomials**.

Store a polynomial as its list of coefficients, lowest power first: 1 + 2x + 3x³ is [1, 2, 0, 3]. Multiply it by x and every term moves up one power: x·(1 + 2x + 3x³) = x + 2x² + 3x⁴, which is [0, 1, 2, 0, 3]. The list shifted right by one place. Multiplying by x² shifts by two, and so on. Multiplying by a general polynomial b is a sum of such shifted copies, so **polynomial multiplication is a matrix whose columns are shifted copies of one list.** That is the pattern above, which is why polynomials are the natural thing to use.

There is one loose end: the shift makes the list one longer each time (the 3x⁴ above has nowhere to go in a list of four). We need a rule that wraps the extra term back into the first n places. That rule is what the word **ring** adds.

## What is a ring?

A **ring** is a set of things where you can add, subtract and multiply, and the answer is always back in the set. The integers mod 12 are one (the clock: 9 + 5 is 2). Whole numbers mod q, which you have used all along, are another. Now we want a ring of polynomials: polynomials with n coefficients, where multiplying two of them always gives another with n coefficients.

To achieve that we pick a rule for what to do with x^n. If we declare x^n = 1, the extra term wraps back with the same sign, and the matrix above (called *circulant*) appears. If we declare x^n = −1, the extra term wraps back with the opposite sign, and we get the *negacyclic* matrix that ML-KEM uses. The next chapters explain the choice (short version: x^n + 1 behaves better algebraically and allows a fast algorithm, the NTT). Everything is still mod q.

## The second payoff: speed

A ring element multiplication is a polynomial multiplication, and polynomials can be multiplied much faster than a general matrix times a vector. The schoolbook method costs n² multiplications, same as the matrix. A technique called the Number Theoretic Transform (Module 9) brings it down to about (n/2)·log₂ n per transform; for n = 256, [lab 30](/labs/lab30-ntt-from-scratch.html) counts 4,352 multiplications for a whole product against 65,536 for schoolbook, about 15 times fewer.

## The middle ground: modules

Ring-LWE puts all the structure in one polynomial. ML-KEM takes a compromise called **Module-LWE**: a small k × k matrix whose entries are polynomials. For ML-KEM-768, k = 3, so the matrix has 3 × 3 = 9 polynomials of 256 numbers each, 2,304 numbers, compared with 589,824 for an unstructured matrix of the same overall size (768 × 768). You keep much of the saving and spread the structure across several independent polynomials instead of one.

## Summary

| | Plain LWE | Ring-LWE | Module-LWE (ML-KEM) |
| --- | --- | --- | --- |
| Entries of A | independent integers | one polynomial | k × k polynomials |
| Numbers to describe A (overall size about 768) | 589,824 | about 768 (one polynomial) | 2,304 for k = 3 |
| Multiplication | n² | n log n with the NTT | n log n per entry |
| Assumption | weakest | strongest (ideal lattices) | in between |

## Where to go next

1. [Polynomial arithmetic](/math/05-polynomial-arithmetic.html): polynomials as lists, adding and multiplying.
2. [Polynomial rings](/math/06-polynomial-rings.html): the wrap rule x^n = −1 and a worked example.
3. [Standard LWE, Ring-LWE and Module-LWE](/kem/01-standard-ring-module-lwe.html): how the matrix is built from a polynomial, step by step.
4. [Ring-LWE scheme](/modules/07-ring-lwe/ch-02-a-ring-lwe-scheme.html) and [lab 29](/labs/lab29-ring-lwe-toy.html): a working toy.

## Educational, not standardized

The tables are for scale and intuition; actual key sizes and costs depend on the exact parameters and implementation.
