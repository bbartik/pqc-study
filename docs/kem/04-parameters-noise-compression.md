# ML-KEM parameter sets, noise and ciphertext compression

*Related labs: [Lab 7](/labs/lab07-noise-failures.html) (noise budget) and [Lab 11](/labs/lab11-mlkem-internals.html).*

## The three parameter sets

From FIPS 203 (Tables 1 and 2). All sets use n = 256 and q = 3,329.

| Set | k | η1 | η2 | du | dv | Failure probability |
| --- | --- | --- | --- | --- | --- | --- |
| ML-KEM-512 | 2 | 3 | 2 | 10 | 4 | 2^-138.8 |
| ML-KEM-768 | 3 | 2 | 2 | 10 | 4 | 2^-164.8 |
| ML-KEM-1024 | 4 | 2 | 2 | 11 | 5 | 2^-174.8 |

The sets differ in module rank **and** in noise (η1, η2) **and** in compression (du, dv).

## Noise: the centered binomial distribution

Small secrets and errors are sampled from a **centered binomial distribution** with parameter η (`SamplePolyCBD`, Algorithm 8). To make one coefficient, draw 2η random bits, add the first η and subtract the sum of the second η. The result is an integer between −η and +η, with 0 most likely. With η = 2 the values are −2 to 2 with probabilities 1/16, 4/16, 6/16, 4/16, 1/16. The bits come from SHAKE256 with a seed, so the sampling is deterministic given the seed.

Each noise coefficient is tiny compared with q = 3,329, but each decrypted coefficient sums hundreds of products of small numbers, so the total noise is analyzed statistically. The tutorial's noise was e·r; real encryption has **three** noise sources:

- the key-generation error e (inside t),
- the encryption error vector e1 (added to u),
- the encryption error e2 (added to v).

## Where the residual noise comes from

In decryption, FIPS 203 computes w = v' − NTT⁻¹(ŝ^T ∘ NTT(u')). If nothing were compressed, this would equal

encode(m) + e^T r + e2 − s^T e1

(the column-convention version of the tutorial's e·r, plus e2 and the s^T e1 term). Compression adds a further error: u' and v' are not exactly u and v. The decrypted value must stay within q/4 ≈ 832 of the right position for the rounded bit to be correct. **The failure probabilities in the table above account for the sampled noise and the compression error together.**

## Compression and decompression

To save bytes, the ciphertext keeps only the top bits of every coefficient (FIPS 203, section 4.2.1):

- **Compress_d(x) = round(2^d · x / q) mod 2^d**
- **Decompress_d(y) = round(q · y / 2^d)**

where rounding goes to the nearest integer, with halves rounded up.

Examples with d = 10:

| x | Compress₁₀(x) | Decompress₁₀ of that | Error |
| --- | --- | --- | --- |
| 1,665 (= round(q/2)) | 512 | 1,665 | 0 |
| 100 | 31 | 101 | 1 |
| 3,000 | 923 | 3,001 | 1 |

The largest possible error from one compress–decompress round trip is about q / 2^(d+1): 2 for d = 10, 1 for d = 11, 104 for d = 4 and 52 for d = 5.

### Why the low-bit loss is acceptable

The error from compressing u is small (at most 2 for du = 10) but it is multiplied by the secret s and summed over many terms. The error from compressing v is larger (up to 104 for dv = 4 and 52 for dv = 5) but it is added just once. Both fit inside the q/4 ≈ 832 budget with very high probability, and the failure probabilities in the table were computed with them included.

### Message encoding

The 32-byte message m is turned into a polynomial with `Decompress_1`: a 0 bit becomes 0 and a 1 bit becomes round(q/2) = **1,665**. Decoding uses `Compress_1`, which maps 0 to 0 and 1 to 1: any coefficient within about 832 of 0 decodes to 0 and the rest to 1. This is exactly the toy scheme's "closer to 0 or q/2" rule, applied to 256 bits at once.

### Ciphertext size

The ciphertext is c1 || c2:

- c1: k polynomials of 256 coefficients at du bits each = 32·du·k bytes.
- c2: one polynomial at dv bits per coefficient = 32·dv bytes.

Total 32·(du·k + dv): ML-KEM-512 gives 32·(10·2 + 4) = 768, ML-KEM-768 gives 32·(10·3 + 4) = 1,088 and ML-KEM-1024 gives 32·(11·4 + 5) = 1,568 bytes.

Without compression every coefficient would need 12 bits, so compression saves about 8 to 17 percent for c1 (du = 11 or 10) and 58 to 67 percent for c2 (dv = 5 or 4).

Next: [SHA-3, SHAKE, the FO transform and implicit rejection](/kem/05-hashing-fo-implicit-rejection.html).
