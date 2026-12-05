# Exercises: Computer Representation and Arithmetic

Taken from the lab docstrings, so each exercise names the lab and code you change. Attempt each before reading the chapters' answers.

## Lab 16: Fixed-width integers and overflow, with the numbers ML-KEM uses

1. Change W to 8. What is wrap_signed(200, 8)? Explain the sign change using the bit pattern.
2. A sum of 256 coefficients, each at most 3328, needs how many bits? Check with safe_width.
3. Find the smallest x >= 0 where x * x overflows signed 16 bits. Confirm with the function.

## Lab 17: Polynomial arithmetic in NumPy, and the dtype trap

1. Random inputs with n = 256 usually fit int32, yet the all-(q-1) input does not. Why is a test on
   random data not enough to prove an implementation safe? (Use the bound from lab 16.)
2. Make the inputs centered (-q/2, q/2]. How much smaller is the largest intermediate value?
3. Time poly_mul_numpy against poly_mul_schoolbook for n = 256. What is the speed ratio, and why?

## Lab 18: Big-integer limbs, Barrett and Montgomery reduction, and bit packing

1. Change the limb size to 8 bits. How many limbs does a 2048-bit number need, and how many word products?
2. The lab prints the range Barrett returns for int16 input. Add one conditional addition of q so the
   result is always in 0..q-1. Why must that step avoid a data-dependent branch in real code?
3. Pack coefficients with a value of 4096 or more. What does pack12 do, and what should a decoder do?
