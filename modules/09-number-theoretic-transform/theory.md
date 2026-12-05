# Theory: Number Theoretic Transform

The chapters, in order, with their opening idea. Intuition comes first in each chapter, notation second.

## [The Number Theoretic Transform](/kem/03-ntt.html)

Multiplying polynomials coefficient by coefficient is slow. But if you **evaluate** both polynomials at many points, multiplying the results at each point is cheap (one multiplication per point). Then you convert back. This is what the FFT does with complex numbers. The **NTT** does the same thing with whole numbers mo
