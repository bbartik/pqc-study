# Side channels and constant-time code

**Why this chapter.** A correct implementation of a secure algorithm can still leak the key through *how* it computes: how long it takes, which memory it touches, how much power it draws. These leaks are a main source of real-world breaks of cryptography, including post-quantum implementations.

## Intuition: the safe that clicks

A safecracker listens to the dial. A wrong digit clicks at a different moment than a right one, so she opens the safe one digit at a time. A naive byte comparison does the same: it stops at the first wrong byte, so its running time reveals how many leading bytes were right.

## The simplest example

[Lab 24](/labs/lab24-timing-side-channel.html) simulates it with a counted step number (so the result is repeatable). With a 6-byte secret tag and an oracle that returns only "equal?" and the step count, the attacker:

1. tries all 256 values for byte 1 and keeps the one that takes the most steps;
2. repeats for byte 2, and so on.

That recovers the tag in about 1,400 queries (at most 256 × 6), compared with about 1.4 × 10¹⁴ for blind guessing. A **constant-step** comparison ORs together all the byte differences and decides at the end; the step count is the same for every input and the attack returns garbage.

## Where this appears in post-quantum code

- **The FO re-encryption check.** ML-KEM decapsulation re-encrypts and compares with the received ciphertext (module 10). That comparison, and the choice between the real shared secret and the implicit-rejection key, must not branch on secret data.
- **Secret-dependent division.** Compilers may turn division by the constant q into a division instruction whose time depends on its operands. Timing attacks of this kind were found in several Kyber implementations (Bernstein et al., KyberSlash). This is why module 4 introduced reduction without division.
- **Secret-dependent memory access and branches** in sampling, NTT and compression code.
- **Power, electromagnetic and fault attacks** on devices an attacker can touch. Countermeasures include masking and redundancy, which cost speed and code complexity.

## What constant time means, and does not

"Constant time" means the running time and memory-access pattern do not depend on secret values. It is a property of compiled code on specific hardware, so it is checked on the compiled binary, not by reading the source. A constant loop count in Python or C does not guarantee it: caches, branch prediction and compiler optimisations can reintroduce data dependence. Use maintained libraries that are written, reviewed and tested for this.

## Educational, not standardized

The lab counts steps; it does not measure time. `hmac.compare_digest` in Python's standard library is the right tool for comparing secret values in Python code.
