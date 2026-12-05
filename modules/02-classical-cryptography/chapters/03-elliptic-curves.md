# Elliptic curves, at a conceptual level

**Why this chapter.** Most real key exchange and signatures today use elliptic curves because their keys are short. They rest on the same kind of hard problem as Diffie-Hellman, in a different group, and they fall to the same quantum attack. Seeing a tiny curve makes "same shape as DH" concrete.

## Intuition: a different way to combine two things

Diffie-Hellman needs a set where you can combine two elements, repeat a combination many times quickly, and not run it backwards. Integers modulo p with multiplication are one such set. Points on an elliptic curve with a geometric "addition" are another.

## The curve and the addition rule

An elliptic curve over a prime field is the set of points (x, y) with y² = x³ + ax + b (mod p), plus a point at infinity O that acts as zero.

To add two points P and Q: draw the line through them, find the third point where it meets the curve, and reflect it across the x-axis. Doubling a point uses the tangent. Over a finite field there is no picture, but the formulas are the same, with slopes computed using a modular inverse.

## A curve you can check by hand

Take y² = x³ + 2x + 2 over p = 17 and the point G = (5, 1).

- 2G = (6, 3); 3G = (10, 6); 4G = (3, 1); 5G = (9, 16); 6G = (16, 13); 7G = (0, 6).
- G has order **19**: 19G = O.

Scalar multiplication kG is fast by double-and-add. Given G and kG, finding k is the **elliptic-curve discrete logarithm problem**.

## ECDH has the shape of DH

With a = 3 and b = 11: A = 3G = (10, 6), B = 11G = (13, 10), shared point 3B = 11A = (9, 1). [Lab 21](/labs/lab21-elliptic-curve-toy.html) runs it and brute-forces the logarithm, which works only because the group has 19 elements.

## Why curves are popular and what protects them

A real curve such as the one used by X25519 has a prime-order subgroup of about 2²⁵² points, so brute force is impossible, and the best known classical attacks cost about the square root of the group size. That is why a 256-bit curve key is roughly as strong classically as a much larger RSA or finite-field DH key. Shor's algorithm (chapter 4) removes that advantage: it breaks the elliptic-curve discrete logarithm in polynomial time.

## Educational, not standardized

The tiny curve is for learning. Deployed curves are standardized, and implementations are constant-time and check that received points are valid.
