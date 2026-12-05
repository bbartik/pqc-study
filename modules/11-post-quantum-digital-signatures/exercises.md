# Exercises: Post-Quantum Digital Signatures

Taken from the lab docstrings, so each exercise names the lab and code you change. Attempt each before reading the chapters' answers.

## Lab 13: The Short Integer Solution (SIS) problem on a toy matrix

1. Use only the first 8 columns of A. Compare the number of solutions for bound 1 and bound 2.
   Why does the count jump?
2. Why does the pigeonhole argument need m * log2(2) > n * log2(q)? Compute the smallest m.
3. Change A so one row is all zeros mod q. What happens to the number of solutions?

## Lab 14: A toy lattice signature with rejection sampling (ML-DSA mechanics, simplified)

1. Use predicted_attempts at ML-DSA-44 sizes (n=256, k=l=4) for beta = 78 and beta = 156.
   Which needs more loop iterations, and why?
2. Call sign() with check_bounds=False and gamma1=250. What fraction of signatures does
   verify() accept?
3. Run leak_demo with gamma = 100000 and 5000 signatures. Does recovery still work? Roughly
   how many signatures would it need?

## Lab 15: Hash-based signatures from scratch: WOTS+ style chains and a Merkle tree

1. Take the example message's digits. Raise any single message digit by one. Show that at
   least one checksum digit then goes down, so the single signature cannot be extended.
2. Change W to 4 (digits of 2 bits). How do the signature size and hash count change?
3. Compute the SLH-DSA-192s signature size by hand from the formula in sizes().
