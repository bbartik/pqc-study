# Exercises: ML-KEM

Taken from the lab docstrings, so each exercise names the lab and code you change. Attempt each before reading the chapters' answers.

## Lab 11: ML-KEM internals, written from FIPS 203

1. Change du from 10 to 6 for ML-KEM-768 (do not use the result for anything).
   What happens to the ciphertext size, and does decapsulation still work?
2. Flip one bit of the ciphertext and decapsulate. Is the output an error?
3. Why does Encaps hash m together with H(ek) before deriving K and r?

## Lab 12: Compare lab 11 with an independent ML-KEM implementation

1. Change one byte of d. Do both implementations still agree?
2. Time both implementations with the public API. Which is faster, and why might a
   real library be thousands of times faster than either?
3. If OpenSSL 3.5 or later is installed, generate an ML-KEM-768 key with the
   openssl command line and compare its encapsulation key size with 1,184 bytes.
