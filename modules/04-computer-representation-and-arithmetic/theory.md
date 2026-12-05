# Theory: Computer Representation and Arithmetic

The chapters, in order, with their opening idea. Intuition comes first in each chapter, notation second.

## [Integers in hardware: words, overflow and two moduli](/modules/04-computer-representation-and-arithmetic/ch-01-integers-in-hardware.html)

A car odometer with three digits shows 999 and then 000. It computes modulo 1000 without being told to. A computer word does the same, with 2^w instead of 1000. A 16-bit word holds 0 to 65,535 and rolls over after 65,535.

## [NumPy, dtypes and the silent overflow](/modules/04-computer-representation-and-arithmetic/ch-02-numpy-and-dtypes.html)

The polynomial 1 + 2x + 3x³ over n = 4 coefficients is the array `[1, 2, 0, 3]`. Adding two polynomials is adding two arrays, then reducing mod q:

## [Big integers and limbs: RSA versus lattices](/modules/04-computer-representation-and-arithmetic/ch-03-big-integers-and-limbs.html)

An RSA modulus is about 2048 bits. No machine word holds that, so software stores it as **limbs**: digits in base 2^32 (or 2^64), the way you write 1,234 as digits in base 10. Multiplication is the schoolbook method you learned, with limbs as digits and carries between them:

## [Modular reduction without division, and packing coefficients into bytes](/modules/04-computer-representation-and-arithmetic/ch-04-reduction-and-packing.html)

Dividing by q is the same as multiplying by 1/q. Pick a large power of two, 2^26, and a whole number v ≈ 2^26 / q. Then multiplying by v and shifting right by 26 estimates the quotient without dividing.
