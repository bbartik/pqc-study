# Exercises: Mathematical Foundations

Taken from the lab docstrings, so each exercise names the lab and code you change. Attempt each before reading the chapters' answers.

## Lab 1: Modular arithmetic

1. What is -50 mod 32? Predict, then check with the code.
2. Which numbers in 0..31 have no inverse mod 32? Why?
3. On a circle of 3329 points, what is the distance between 3300 and 5?

## Lab 2: Vectors, matrices, dot products and transposes

1. Multiply a 3x2 matrix by a 2x4 matrix. What shape results?
2. Show that transposing twice returns the original matrix.
3. Why can you not multiply a 2x3 matrix by a 2x3 matrix?

## Lab 3: Linear systems and Gaussian elimination, with and without errors

1. Change q to 31 (prime). Does every nonzero pivot work now?
2. Pick columns 1 and 2 of A. Why does elimination fail mod 32?
3. With 3 noisy equations and 2 unknowns, how could you notice the noise?

## Lab 26: Primes, the extended Euclidean algorithm, and fast modular exponentiation

1. Find the inverse of 17 modulo 3329 by hand with the extended Euclidean steps printed by ext_gcd_steps.
2. Compute 3^1000 mod 3329 with fast_pow and count the multiplications. Compare with 999.
3. Find a composite number n and an a coprime to n with a^(n-1) = 1 mod n (a Fermat liar). Why does this make Fermat a poor primality proof?
