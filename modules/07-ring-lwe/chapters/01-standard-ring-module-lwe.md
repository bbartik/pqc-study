# Standard LWE, Ring-LWE and Module-LWE

> **Educational simplification.** The toy scheme in the [LWE tutorial](/lwe/) is Regev-style and insecure. This page and the next five show how the real standard, FIPS 203 (ML-KEM), changes it. Where a statement describes the standardized algorithm, it says so.

## The problem stays the same

All three variants hide a secret behind noisy linear equations:

**b = sA + e (mod q)** (row convention, as in the tutorial) or **t = As + e** (column convention, as in FIPS 203).

What changes is *what the entries are* and *how big A is*.

## Standard LWE: entries are integers

In the tutorial, A was a 2 × 3 grid of integers. A real plain-LWE scheme needs hundreds of rows and columns to be hard, so A has tens of thousands of integers. Public keys are large. FrodoKEM, a plain-LWE KEM that is not a NIST standard, has public keys of about 9.6 KB for its smallest parameter set, compared with 800 bytes for the smallest ML-KEM.

## Ring-LWE: entries are polynomials

*New to rings? Read [Why rings? From a big matrix to one polynomial](/math/01-why-rings-from-a-matrix-to-a-polynomial.html) first; it explains the problem this section solves.*

Replace each integer by a polynomial in the ring R_q = Z_q[x]/(x^n + 1) ([polynomial rings](/math/06-polynomial-rings.html)). One polynomial of n coefficients now describes a whole n × n block, because multiplying by a polynomial is multiplying by a structured matrix.

### Worked example: a polynomial is a matrix

The claim is that multiplying by a fixed polynomial a is the same as multiplying a vector by some matrix. Here is how to build that matrix from nothing, with n = 4 and q = 17.

**Step 0: write polynomials as lists.** A polynomial is stored as its coefficients, lowest power first. Take a = 1 + 2x + 3x³. It has no x² term, so a = [1, 2, 0, 3]. Another polynomial b = b0 + b1·x + b2·x² + b3·x³ is stored as [b0, b1, b2, b3]. We want a·b, computed in the ring, where x⁴ = −1.

**Step 1: split b into its pieces.** Multiplication distributes over addition, so

a·b = b0·(a) + b1·(x·a) + b2·(x²·a) + b3·(x³·a).

The unknowns b0 to b3 are just numbers multiplying four fixed polynomials: a, x·a, x²·a and x³·a. That is exactly what a matrix–vector product is: b0 times the first column, plus b1 times the second column, and so on. So **column j of the matrix is the coefficient list of xʲ·a**. We only need to compute those four lists.

**Step 2: compute x·a.** Multiplying by x moves every term up one power:

x·a = x + 2x² + 0·x³ + 3x⁴.

The last term has x⁴, which the ring replaces with −1, so 3x⁴ = −3. That term lands back at the front, with its sign flipped:

x·a = −3 + x + 2x² + 0·x³ → [−3, 1, 2, 0].

Rule for one multiplication by x: shift every coefficient one place to the right, and the coefficient that falls off the end comes back at the front **negated**.

**Step 3: repeat.** Apply the same rule to the previous result each time.

| Polynomial | Coefficients | How it was obtained |
| --- | --- | --- |
| a | [ 1, 2, 0, 3] | given |
| x·a | [−3, 1, 2, 0] | shift a; the 3 falls off and returns as −3 |
| x²·a | [ 0, −3, 1, 2] | shift x·a; the 0 falls off and returns as −0 = 0 |
| x³·a | [−2, 0, −3, 1] | shift x²·a; the 2 falls off and returns as −2 |

**Step 4: use them as columns.** Putting the four lists side by side as columns gives the matrix:

```
        a   x·a  x²·a  x³·a
     |  1   -3    0    -2  |   | b0 |
M =  |  2    1   -3     0  | · | b1 |
     |  0    2    1    -3  |   | b2 |
     |  3    0    2     1  |   | b3 |
```

In general, with a = [a0, a1, a2, a3], the same procedure gives

```
| a0  -a3  -a2  -a1 |
| a1   a0  -a3  -a2 |
| a2   a1   a0  -a3 |
| a3   a2   a1   a0 |
```

Each column is the previous column moved down one place, with the entry that falls off the bottom returning at the top with a minus sign. Because of that, the whole matrix is determined by the first column, which is a itself: n numbers describe n × n entries.

**Step 5: check it.** Take b = 4 + x², that is [4, 0, 1, 0]. Using the matrix, the result is 4 times column 0 plus 1 times column 2:

4·[1, 2, 0, 3] + 1·[0, −3, 1, 2] = [4, 8 − 3, 1, 12 + 2] = **[4, 5, 1, 14]**.

Now multiply the polynomials directly: (1 + 2x + 3x³)(4 + x²) = 4 + 8x + x² + 14x³ + 3x⁵. Since x⁵ = x·x⁴ = −x, the last term is −3x, giving 4 + 5x + x² + 14x³ = [4, 5, 1, 14]. The two methods agree.

All arithmetic here is mod 17. A negative entry such as −3 is stored as 17 − 3 = 14, and results are reduced into 0 to 16; these small numbers happen not to need reducing. The same product is computed by direct polynomial multiplication in the [polynomial rings chapter](/math/06-polynomial-rings.html) and in [lab 9](/labs/lab09-polynomial-arithmetic.html), and [lab 29](/labs/lab29-ring-lwe-toy.html) builds this matrix in code.

So a ring element stores n numbers but acts like an n × n matrix. A public key shrinks by roughly a factor of n.

The trade-off is structure. The matrix is no longer arbitrary, so the problem is a different assumption from plain LWE. Today no attack is known that exploits the structure for the parameters used in ML-KEM, but the structure is the reason cryptographers prefer to keep the amount of it small.

## Module-LWE: a matrix of polynomials

Module-LWE sits in between. A is a **k × k matrix whose entries are polynomials**. The secret s is a vector of k polynomials, and so are e, r and the other noise vectors.

| Variant | Entries of A | Public key size | Flexibility |
| --- | --- | --- | --- |
| Standard LWE | integers | large | change matrix size |
| Ring-LWE | 1 polynomial (k = 1) | small | change the ring size n, which also changes the NTT code |
| Module-LWE | k × k polynomials | medium | change k, keep the same ring and the same fast code |

ML-KEM and ML-DSA use Module-LWE. ML-KEM fixes the ring at n = 256 and q = 3,329, and varies k between 2 (ML-KEM-512), 3 (ML-KEM-768) and 4 (ML-KEM-1024). The underlying lattice dimension is 256·k: 512, 768 or 1,024. All three sets reuse the same polynomial arithmetic, which keeps implementations small and fast.

## What you carry forward

- Everything in the tutorial (key generation, the same r in u and v, cancellation, rounding, the q/4 threshold) works the same way. Only the objects changed: integers became polynomials.
- An encapsulation key holds k polynomials (384 bytes each, at 12 bits per coefficient) plus a 32-byte seed from which A is regenerated. That gives the 384k + 32 byte formula: 800, 1,184 and 1,568 bytes.

Next: [polynomial multiplication and the ring x^256 + 1](/kem/02-polynomial-multiplication.html).
