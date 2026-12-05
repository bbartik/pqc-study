# Notation map: tutorial to FIPS 203

This page lists every place where the educational LWE tutorial and the standard differ, so you can read FIPS 203 without being confused by the change of notation.

> **Educational and insecure** refers only to the tutorial scheme. The right-hand column is the standardized algorithm.

## Convention changes

| Topic | Tutorial | FIPS 203 |
| --- | --- | --- |
| Vector orientation | Row vectors: b = sA + e | Column vectors: t = As + e |
| Transposes | None needed for the key | Â^T is used in encryption |
| Domain | Plain numbers | Polynomials, usually kept in the NTT domain (hat notation, ŝ, t̂, Â) |
| Modulus | q = 32, even, so q/2 exists | q = 3,329, odd and prime; the message is encoded at round(q/2) = 1,665 |
| Message | One bit m | A 256-bit (32-byte) message m, chosen at random by Encaps |

## Variable map

| Tutorial | FIPS 203 | Notes |
| --- | --- | --- |
| A (n × m integers, public) | Â (k × k ring elements in NTT form) | Not sent: regenerated from the 32-byte seed ρ with SHAKE128 |
| s | s, stored as ŝ in dk | A vector of k small polynomials from SamplePolyCBD with η1 |
| e | e, folded into ê | Same distribution as s |
| b = sA + e | t = As + e, stored as t̂ | ek = ByteEncode₁₂(t̂) ‖ ρ |
| Public key (A, b) | ek | 384k + 32 bytes |
| Secret key s | dk | dk_pke ‖ ek ‖ H(ek) ‖ z |
| r (random column) | r, a vector of k small polynomials | Not chosen freely: derived from (K, r) = G(m ‖ H(ek)) |
| u = Ar | u = NTT⁻¹(Â^T ∘ r̂) + e1 | Adds an error vector e1 (η2) |
| v = b·r + m·q/2 | v = NTT⁻¹(t̂^T ∘ r̂) + e2 + Decompress₁(m) | Adds an error e2 (η2) |
| (u, v) | c = c1 ‖ c2 | Compressed: Compress_du(u) and Compress_dv(v) |
| d = v − s·u | w = v′ − NTT⁻¹(ŝ^T ∘ NTT(u′)) | v′ and u′ are the decompressed values |
| Round to nearer of 0 and q/2 | m = Compress₁(w) | Per coefficient, 256 bits |
| Decryption failure when \|e·r\| ≥ q/4 | Failure when the total noise (e^T r + e2 − s^T e1 + compression error) reaches about q/4 | 2^-138.8 to 2^-174.8 |

## What the tutorial leaves out

| Feature | Tutorial | ML-KEM |
| --- | --- | --- |
| Ring structure | None | R_q = Z_q[x]/(x^256 + 1) |
| Module rank k | 2 × 3 matrix of integers | k = 2, 3 or 4, over polynomials |
| NTT | None | Yes |
| Extra encryption noise e1, e2 | None | Yes |
| Compression | None | du, dv bits per coefficient |
| Hashing and SHAKE | None | G, H, J, XOF, PRF |
| FO transform and implicit rejection | None | Yes; makes it chosen-ciphertext secure |
| Input validation | None | Encapsulation key check and ciphertext length checks |
| Parameter size | Dimension 2, q = 32 | Lattice dimension 512 to 1,024 |

## How to read FIPS 203 with this tutorial

1. Read section 4 (conventions, NTT, sampling, compression).
2. Read Algorithms 13 to 15 (K-PKE) and compare with the tutorial's key generation, encryption and decryption.
3. Read Algorithms 16 to 18 and 19 to 21 (the ML-KEM layer) and compare with [the FO page](/kem/05-hashing-fo-implicit-rejection.html).
4. Run [lab 11](/labs/lab11-mlkem-internals.html), which follows the same numbering.

Source: [FIPS 203](https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.203.pdf).
