# Module 5: Lattice Foundations

**Status:** Complete  
**Estimated study time:** 5 to 6 hours

## Why this module

Lattices are the geometry behind LWE and SIS. Seeing a lattice, and why a good basis makes problems easy while a bad basis hides them, explains what the security assumption really says.

## Prerequisites

- Module 1

## Concepts

- Lattices and bases
- Unimodular changes of basis
- Shortest and closest vector problems (SVP, CVP)
- Good and bad bases, the Hadamard ratio
- Babai rounding and Gauss reduction
- Why LWE is a lattice problem

## Reading order

1. [Introduction to lattices](/math/07-lattices.html)
2. [Good and bad bases](/modules/05-lattice-foundations/ch-08-good-and-bad-bases.html)

Then read [Theory](theory.html) for the summary, work through [Worked examples](worked-examples.html), do the [Exercises](exercises.html), and check [References](references.html).

## Labs

Each lab is educational and **not for production**. Run from the repository root:

```
cd modules/05-lattice-foundations/labs
python3 lab28_good_and_bad_bases.py
```

- [Lab 28: Good and bad bases of a lattice, Babai rounding, and Gauss reduction](/labs/lab28-good-and-bad-bases.html)

Tests: `python3 -m pytest modules/05-lattice-foundations/tests`. Every lab prints fixed output (fixed seeds) that the tests compare against its docstring.

## Completion criteria

- [ ] You can describe a lattice as integer combinations of basis vectors.
- [ ] You can state SVP and CVP and say which is hard in high dimension.
- [ ] You can build a bad basis of a lattice from a good one and explain why it is the same lattice.
- [ ] You can show Babai rounding succeed on a good basis and fail on a bad one.
- [ ] Lab 28 runs and its tests pass.

## Navigation

Previous: [Module 4: Computer Representation and Arithmetic](/modules/04-computer-representation-and-arithmetic/)  
Next: [Module 6: Polynomial Arithmetic](/modules/06-polynomial-arithmetic/)  
[All modules](/modules/)
