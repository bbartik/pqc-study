# Module 4: Computer Representation and Arithmetic

**Status:** Complete  
**Estimated study time:** 5 to 6 hours

## Why this module

Cryptographic code is arithmetic on fixed-width machine integers. Overflow, signed versus unsigned, and packing decide whether an implementation is correct and constant-time. Mathematically correct code can still be wrong on a computer.

## Prerequisites

- Modules 1, 3 and 6
- NumPy (pip install -r requirements.txt)

## Concepts

- Fixed-width integers, two's complement and overflow
- Choosing a width from a bound
- NumPy dtypes and silent overflow
- RSA big-integer limbs versus LWE small coefficients
- Barrett and Montgomery reduction
- Bit packing (ByteEncode12) and rejecting malformed input

## Reading order

1. [Integers in hardware: words, overflow and two moduli](/modules/04-computer-representation-and-arithmetic/ch-01-integers-in-hardware.html)
2. [NumPy, dtypes and the silent overflow](/modules/04-computer-representation-and-arithmetic/ch-02-numpy-and-dtypes.html)
3. [Big integers and limbs: RSA versus lattices](/modules/04-computer-representation-and-arithmetic/ch-03-big-integers-and-limbs.html)
4. [Modular reduction without division, and packing coefficients into bytes](/modules/04-computer-representation-and-arithmetic/ch-04-reduction-and-packing.html)

Then read [Theory](theory.html) for the summary, work through [Worked examples](worked-examples.html), do the [Exercises](exercises.html), and check [References](references.html).

## Labs

Each lab is educational and **not for production**. Run from the repository root:

```
cd modules/04-computer-representation-and-arithmetic/labs
python3 lab16_integer_overflow.py
python3 lab17_numpy_polynomial_arithmetic.py
python3 lab18_limbs_reduction_packing.py
```

- [Lab 16: Fixed-width integers and overflow, with the numbers ML-KEM uses](/labs/lab16-integer-overflow.html)
- [Lab 17: Polynomial arithmetic in NumPy, and the dtype trap](/labs/lab17-numpy-polynomial-arithmetic.html)
- [Lab 18: Big-integer limbs, Barrett and Montgomery reduction, and bit packing](/labs/lab18-limbs-reduction-packing.html)

Tests: `python3 -m pytest modules/04-computer-representation-and-arithmetic/tests`. Every lab prints fixed output (fixed seeds) that the tests compare against its docstring.

## Completion criteria

- [ ] You can say what wrap_signed(200, 8) is and why.
- [ ] You can compute the bit width needed for a 256-term sum of coefficients below q = 3329.
- [ ] You can show an int16 or int32 polynomial product going wrong and fix it by choosing the dtype from a bound.
- [ ] You can explain why 256 coefficients pack into 384 bytes and where 1184 bytes for an ML-KEM-768 public key comes from.
- [ ] Labs 16 to 18 run and their tests pass.

## Navigation

Previous: [Module 3: Learning With Errors](/modules/03-learning-with-errors/)  
Next: [Module 5: Lattice Foundations](/modules/05-lattice-foundations/)  
[All modules](/modules/)
