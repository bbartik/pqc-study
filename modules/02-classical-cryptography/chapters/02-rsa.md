# RSA

**Why this chapter.** RSA is the other classical building block: it gives encryption and signatures from one idea, and it is the first thing Shor's algorithm breaks. Seeing the full mechanism with small numbers shows exactly which step quantum computers attack.

## Intuition: a lock anyone can close

Multiplying two primes is easy. Un-multiplying their product, **factoring**, is believed hard for large numbers. RSA builds a padlock anyone can snap shut (the public key) but only the person who knows the factors can open (the private key).

## The algorithm, with small numbers

1. Choose primes p = 61 and q = 53. Then **n = pq = 3233**.
2. Compute φ = (p − 1)(q − 1) = 60 · 52 = **3120**.
3. Choose e coprime to φ: **e = 17**.
4. Compute d with e·d ≡ 1 (mod φ): **d = 2753** (17 · 2753 = 46,801 = 15 · 3120 + 1).

Public key (3233, 17). Private key 2753.

Encrypt m = 65: c = 65¹⁷ mod 3233 = **2790**. Decrypt: 2790²⁷⁵³ mod 3233 = **65**.

**Why it works.** e·d = 1 + kφ, and Euler's theorem says m^φ ≡ 1 modulo n for m coprime to n, so m^(ed) = m · (m^φ)^k ≡ m.

**Why factoring breaks it.** Anyone who knows p and q computes φ and then d = e⁻¹ mod φ. [Lab 20](/labs/lab20-textbook-rsa.html) does this from the factor 53. It also factors two larger toy moduli: trial division needs about √n steps, Pollard's rho about n^(1/4). Both are hopeless against a 2048-bit modulus; the best known classical algorithms are sub-exponential, not polynomial.

## Textbook RSA is not RSA as used

The lab uses unpadded RSA to show two defects:

- **Deterministic.** Encrypting 65 twice gives 2790 twice, so an observer can see repeated messages.
- **Malleable.** Multiply a ciphertext by 2¹⁷ and it decrypts to 2m. An attacker can change a message without knowing it.

Deployed RSA uses randomized padding schemes (OAEP for encryption, PSS for signatures) and large keys. The point of this chapter is the number theory, not a recipe.

## Signatures

Signing runs the same exponentiation the other way: signature = hash^d mod n, verified by raising to e. Module 11 covers the post-quantum signature designs that replace this.

## Educational, not standardized

Tiny keys, no padding, not constant-time. Never use code like this to protect data.
