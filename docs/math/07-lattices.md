# Introduction to lattices

## A lattice is a grid

Take two vectors, say v₁ = [2, 1] and v₂ = [1, 3]. Every point you can reach by adding whole-number multiples of v₁ and v₂ forms a **lattice**:

a·v₁ + b·v₂ for whole numbers a and b.

Examples: [0,0], [2,1], [1,3], [3,4] (= v₁ + v₂), [−1,2] (= v₂ − v₁), and so on, forever, in a regular pattern.

The same lattice can be described by many different pairs of vectors. A **good basis** has short vectors that are nearly at right angles. A **bad basis** uses long vectors that point in almost the same direction. They describe identical points, but only the good basis makes problems easy.

## Hard problems on lattices

| Problem | In plain words |
| --- | --- |
| Shortest vector problem (SVP) | Find the nonzero lattice point nearest the origin. |
| Closest vector problem (CVP) | Given a point *near* the lattice, find the lattice point it is closest to. |

In two dimensions both are easy. In hundreds of dimensions, no efficient method is known, on classical or quantum computers. Best known attacks are lattice reduction algorithms (LLL, then BKZ with sieving) whose cost grows quickly with dimension.

## Where LWE fits

Recall b = sA + e. The values sA lie on a lattice built from A and q. The error e pushes b slightly **off** the lattice. To find s you must find the lattice point nearest to b, which is the closest vector problem (specifically, a bounded-distance decoding version of it).

- **Without e**, b sits exactly on the lattice and you can solve for s by elimination.
- **With e**, you are off-lattice and need the nearest point. With a good basis that is easy, but the public key hands you only a bad basis, and finding a good one is the hard part.

The owner of s is not solving the hard problem. She knows s, so she can strip off the structure directly. This asymmetry is the same idea as every public-key system.

## Geometric picture

Draw lattice points as dots. A small error moves b a short step from one dot. A decoder that knows which dot is the true one can say "b was meant to be here." Someone with only a bad basis cannot tell which of the many nearby dots is the true one.

This is also why **noise size** matters. Too little noise and the problem is easy. Too much and even the legitimate decryptor picks the wrong dot. The LWE tutorial calls that wrong-dot event a decryption failure.
