# Theory: Post-Quantum Digital Signatures

The chapters, in order, with their opening idea. Intuition comes first in each chapter, notation second.

## [SIS: finding short vectors](/sigs/01-sis.html)

The KEM side of this course is built on Learning With Errors (LWE). The signature side is built on its sibling, the **Short Integer Solution** problem (SIS). Both start from the same kind of matrix A. They ask for different things.

## [Fiat-Shamir with aborts](/sigs/02-fiat-shamir-aborts.html)

ML-DSA and its ancestor Dilithium follow one pattern: turn an interactive proof of knowledge into a signature, and repair the one place where the proof would leak the key.

## [ML-DSA (FIPS 204): the standardized algorithm](/sigs/03-ml-dsa.html)

ML-DSA (Module-Lattice-Based Digital Signature Algorithm) is the NIST general-purpose signature standard, derived from CRYSTALS-Dilithium. It is the signature counterpart of ML-KEM: both work over the same kind of ring and both rely on Module-LWE, with ML-DSA also relying on Module-SIS ([SIS chapter](/sigs/01-sis.html)

## [SLH-DSA (FIPS 205): signatures from hashes alone](/sigs/04-slh-dsa.html)

ML-DSA depends on lattice assumptions. If a lattice attack appeared, every ML-KEM and ML-DSA deployment would be affected together. SLH-DSA (Stateless Hash-Based Digital Signature Algorithm, derived from SPHINCS+) depends only on properties of its hash function, with no algebraic structure to attack. The price is large

## [FN-DSA (FIPS 206 draft): compact lattice signatures](/sigs/05-fn-dsa.html)

NIST selected Falcon in 2022 and named the future standard FN-DSA (FIPS 206). In the latest NIST message I found, from 13 April 2026 on the NIST post-quantum forum, a NIST representative said the draft was "in the administrative approval chain" and that there was no concrete release date. It may have moved since. Check

## [HQC: a code-based backup KEM](/sigs/06-hqc.html)

ML-KEM rests on module lattices. HQC (Hamming Quasi-Cyclic) rests on a different problem: decoding random quasi-cyclic codes in the Hamming metric. A break of module lattices would not break HQC, and the reverse. NIST's guidance is to keep migrating to ML-KEM now and treat HQC as insurance.

## [The whole map: from the hard problems to the five algorithms](/sigs/07-the-whole-map.html)

This page ties the course together. Each NIST post-quantum algorithm sits on one hard problem. Knowing which one tells you what a future attack would break and what would survive.
