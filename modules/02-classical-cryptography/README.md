# Module 2: Classical Cryptography

**Status:** Complete  
**Estimated study time:** 6 to 8 hours

## Why this module

Post-quantum cryptography replaces specific classical mechanisms. You need to know what Diffie-Hellman, RSA and elliptic curves do, what they assume, and why Shor's algorithm breaks them, to see what must be replaced and what need not be.

## Prerequisites

- Module 1 (modular arithmetic, modular inverses)

## Concepts

- The key-exchange problem and Diffie-Hellman
- The discrete logarithm problem
- RSA and factoring
- Elliptic curves as another group with the same shape
- Forward secrecy and harvest now, decrypt later
- Period finding: what Shor's algorithm does and does not break

## Reading order

1. [The key-exchange problem and Diffie-Hellman](/modules/02-classical-cryptography/ch-01-key-exchange-and-diffie-hellman.html)
2. [RSA](/modules/02-classical-cryptography/ch-02-rsa.html)
3. [Elliptic curves, at a conceptual level](/modules/02-classical-cryptography/ch-03-elliptic-curves.html)
4. [Forward secrecy, hardness assumptions, and what Shor's algorithm breaks](/modules/02-classical-cryptography/ch-04-why-quantum-breaks-it.html)

Then read [Theory](theory.html) for the summary, work through [Worked examples](worked-examples.html), do the [Exercises](exercises.html), and check [References](references.html).

## Labs

Each lab is educational and **not for production**. Run from the repository root:

```
cd modules/02-classical-cryptography/labs
python3 lab19_diffie_hellman.py
python3 lab20_textbook_rsa.py
python3 lab21_elliptic_curve_toy.py
python3 lab22_order_finding_and_shor.py
```

- [Lab 19: Diffie-Hellman key exchange and the discrete logarithm, on toy numbers](/labs/lab19-diffie-hellman.html)
- [Lab 20: Textbook RSA on toy numbers, and why it is not RSA as deployed](/labs/lab20-textbook-rsa.html)
- [Lab 21: A toy elliptic curve group, ECDH and its discrete logarithm](/labs/lab21-elliptic-curve-toy.html)
- [Lab 22: Order finding, the part of Shor's algorithm a quantum computer speeds up](/labs/lab22-order-finding-and-shor.html)

Tests: `python3 -m pytest modules/02-classical-cryptography/tests`. Every lab prints fixed output (fixed seeds) that the tests compare against its docstring.

## Completion criteria

- [ ] You can run a Diffie-Hellman exchange with p = 23 by hand and say what the eavesdropper must compute.
- [ ] You can generate a toy RSA key, encrypt and decrypt, and say why factoring n breaks it.
- [ ] You can add two points on a small elliptic curve and say how ECDH mirrors DH.
- [ ] You can turn a known order into a factor of N and say which step Shor's algorithm speeds up.
- [ ] You can say which primitives a quantum computer breaks and which it only weakens.
- [ ] Labs 19 to 22 run and their tests pass.

## Navigation

Previous: [Module 1: Mathematical Foundations](/modules/01-mathematical-foundations/)  
Next: [Module 3: Learning With Errors](/modules/03-learning-with-errors/)  
[All modules](/modules/)
