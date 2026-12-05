# Module 3: Learning With Errors

**Status:** Complete (core); expansion planned  
**Estimated study time:** 8 to 10 hours

## Why this module

LWE is the problem underneath ML-KEM and ML-DSA. The module builds a full working LWE encryption scheme with numbers small enough to follow, then shows exactly where the noise helps and where it hurts.

## Prerequisites

- Module 1

## Concepts

- The LWE problem and its decision and search forms
- Key generation, encryption, decryption
- Why decryption works: the algebra of cancellation
- Noise budget and decryption failure
- A deliberately weak instance that brute force can break

## Reading order

1. [Setup, notation and the worked example](/lwe/01-setup-and-notation.html)
2. [Key generation](/lwe/02-key-generation.html)
3. [Encryption](/lwe/03-encryption.html)
4. [Decryption and the algebra of cancellation](/lwe/04-decryption.html)
5. [Noise and decryption failure](/lwe/05-noise-and-failure.html)

Then read [Theory](theory.html) for the summary, work through [Worked examples](worked-examples.html), do the [Exercises](exercises.html), and check [References](references.html).

## Labs

Each lab is educational and **not for production**. Run from the repository root:

```
cd modules/03-learning-with-errors/labs
python3 lab04_lwe_keygen.py
python3 lab05_lwe_encrypt.py
python3 lab06_lwe_decrypt.py
python3 lab07_noise_failures.py
python3 lab08_bruteforce_weak_lwe.py
```

- [Lab 4: LWE key generation](/labs/lab04-lwe-keygen.html)
- [Lab 5: LWE encryption](/labs/lab05-lwe-encrypt.html)
- [Lab 6: LWE decryption and the algebra of cancellation](/labs/lab06-lwe-decrypt.html)
- [Lab 7: Noise budget and decryption failures](/labs/lab07-noise-failures.html)
- [Lab 8: Brute-force recovery of an intentionally weak LWE secret](/labs/lab08-bruteforce-weak-lwe.html)

Tests: `python3 -m pytest modules/03-learning-with-errors/tests`. Every lab prints fixed output (fixed seeds) that the tests compare against its docstring.

## Completion criteria

- [ ] You can write down b = As + e and say which parts are public and which secret.
- [ ] You can derive the decryption residual and state the condition for correct decryption.
- [ ] You can explain why too little noise is insecure and too much noise breaks decryption.
- [ ] Labs 4 to 8 run, and you can force and explain a decryption failure.

## Navigation

Previous: [Module 2: Classical Cryptography](/modules/02-classical-cryptography/)  
Next: [Module 4: Computer Representation and Arithmetic](/modules/04-computer-representation-and-arithmetic/)  
[All modules](/modules/)
