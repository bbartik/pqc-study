# Exercises: Number Theoretic Transform

Taken from the lab docstrings, so each exercise names the lab and code you change. Attempt each before reading the chapters' answers.

## Lab 30: The Number Theoretic Transform from scratch, and why ML-KEM's is incomplete

1. Replace q = 17, n = 8 by q = 97, n = 8. Which psi does find_psi return, and does the multiplication still match?
2. Time poly_mul_ntt against poly_mul_schoolbook for n = 256, q = 12289 with time.perf_counter. What is the ratio, and does it match the multiplication counts?
3. Why can ML-KEM, with q = 3329, not use find_psi(3329, 256)? What does it do instead?
