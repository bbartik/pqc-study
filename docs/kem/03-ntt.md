# The Number Theoretic Transform

*Related lab: [Lab 11, ML-KEM internals](/labs/lab11-mlkem-internals.html), which includes a working NTT and a check against schoolbook multiplication.*

## The idea in one paragraph

Multiplying polynomials coefficient by coefficient is slow. But if you **evaluate** both polynomials at many points, multiplying the results at each point is cheap (one multiplication per point). Then you convert back. This is what the FFT does with complex numbers. The **NTT** does the same thing with whole numbers mod q, so there are no rounding errors.

## What FIPS 203 does

Because 17 is a primitive 256th root of unity mod 3,329, the polynomial x^256 + 1 factors completely into **128 quadratic factors**:

x^256 + 1 = ∏ (x² − ζ^(2·BitRev7(i)+1)) for i = 0 to 127.

The NTT of a polynomial f is the list of its remainders modulo each factor: 128 pairs of numbers, 256 numbers in total, so the NTT has the same size as the input. FIPS 203 calls this representation f̂ ("f hat").

Multiplication in the NTT domain is done **pair by pair**: each pair (a0, a1) is a degree-1 polynomial a0 + a1·x modulo x² − γ, and the product of two such pairs is

(a0·b0 + a1·b1·γ,  a0·b1 + a1·b0).

FIPS 203 calls this `BaseCaseMultiply` (Algorithm 12) and the pair-by-pair product `MultiplyNTTs` (Algorithm 11).

## Cost

- The forward transform has 7 layers of 128 butterfly operations each (896 butterflies), compared with 65,536 multiplications for schoolbook multiplication.
- A multiplication is: transform both inputs, multiply 128 pairs, transform back. In ML-KEM many values stay in the NTT domain, so the transforms are shared.

## What stays in the NTT domain

FIPS 203 stores the public vector as t̂ = Â∘ŝ + ê in the encapsulation key, and ŝ in the decapsulation key, in NTT form. The matrix Â is also defined directly in the NTT domain: `SampleNTT` produces uniformly random NTT-domain coefficients from the seed ρ, so Â never has to be transformed. This works because a uniformly random polynomial and a uniformly random NTT image are the same distribution.

## The two directions

| Function | FIPS 203 | Notes |
| --- | --- | --- |
| NTT | Algorithm 9 | 7 layers, `len` from 128 down to 2, uses a table of ζ powers in bit-reversed order |
| NTT⁻¹ | Algorithm 10 | Runs the layers backwards, then multiplies every coefficient by 128⁻¹ mod q = 3,303 |
| MultiplyNTTs | Algorithm 11 | 128 independent pair products |

The "incomplete" last layer (stopping at degree-1 factors) is what the 512th-root remark on the previous page refers to. It costs a little, but q = 3,329 is what ML-KEM chose, so the transform is incomplete by design.

## Educational versus standardized

Everything on this page is the standardized operation, not a simplification. The simplification is only in what you built earlier: the tutorial multiplied integers, and [lab 10](/labs/lab10-module-lwe.html) multiplied polynomials with schoolbook arithmetic. [Lab 11](/labs/lab11-mlkem-internals.html) uses the real NTT.

Next: [parameter sets, noise and compression](/kem/04-parameters-noise-compression.html).
