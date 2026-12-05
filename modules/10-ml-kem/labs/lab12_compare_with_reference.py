"""Lab 12: Compare lab 11 with an independent ML-KEM implementation.

EDUCATIONAL ONLY. Requires one extra package:  pip install kyber-py
(kyber-py is a pure-Python implementation that follows FIPS 203; it is also for
learning, not for production. For production use a maintained, validated library
such as OpenSSL 3.5 or later, BoringSSL, or liboqs-based builds.)

Learning objectives
  * Validate your own implementation against an independent one using the
    deterministic internal interfaces (fixed d, z, m) so outputs must match exactly.
  * Cross-decapsulate: encapsulate with one implementation and decapsulate with the other.
  * Confirm that implicit rejection gives identical output on tampered ciphertexts.
  * Understand why matching a reference is necessary but not sufficient: official
    test vectors (NIST ACVP) and a validated module are what production needs.

Mathematical background
  FIPS 203 defines ML-KEM.KeyGen_internal(d, z) and ML-KEM.Encaps_internal(ek, m)
  as deterministic functions. Given the same d, z and m, every correct
  implementation must produce byte-identical ek, dk, ciphertext and shared secret.
  That makes cross-implementation comparison a strong correctness test.

Expected output
  ML-KEM-512: ek=match dk=match ct=match secret=match decaps=match rejection=match
  ML-KEM-768: ek=match dk=match ct=match secret=match decaps=match rejection=match
  ML-KEM-1024: ek=match dk=match ct=match secret=match decaps=match rejection=match
  ML-KEM-512 cross-decapsulation: lab11->ref True, ref->lab11 True
  ML-KEM-768 cross-decapsulation: lab11->ref True, ref->lab11 True
  ML-KEM-1024 cross-decapsulation: lab11->ref True, ref->lab11 True
  All checks passed.

Exercises
  1. Change one byte of d. Do both implementations still agree?
  2. Time both implementations with the public API. Which is faster, and why might a
     real library be thousands of times faster than either?
  3. If OpenSSL 3.5 or later is installed, generate an ML-KEM-768 key with the
     openssl command line and compare its encapsulation key size with 1,184 bytes.
"""
import hashlib
import sys

import lab11_mlkem_internals as mine

try:
    from kyber_py.ml_kem import ML_KEM_512, ML_KEM_768, ML_KEM_1024
except ImportError:  # pragma: no cover
    ML_KEM_512 = ML_KEM_768 = ML_KEM_1024 = None

REF = {"ML-KEM-512": ML_KEM_512, "ML-KEM-768": ML_KEM_768, "ML-KEM-1024": ML_KEM_1024}


def compare(name, d, z, m):
    """Return dict of booleans comparing lab 11 against kyber-py for fixed d, z, m."""
    ref = REF[name]
    ek1, dk1 = mine.keygen_internal(d, z, name)
    ek2, dk2 = ref._keygen_internal(d, z)
    K1, c1 = mine.encaps_internal(ek1, m, name)
    K2, c2 = ref._encaps_internal(ek2, m)
    bad = bytearray(c1); bad[5] ^= 0x40
    return dict(ek=ek1 == ek2, dk=dk1 == dk2, ct=c1 == c2, secret=K1 == K2,
                decaps=mine.decaps_internal(dk1, c1, name) == ref.decaps(dk2, c2),
                rejection=mine.decaps_internal(dk1, bytes(bad), name) == ref.decaps(dk2, bytes(bad)))


def cross_check(name):
    """Random keys from the reference, used through lab 11 and the other way round."""
    ref = REF[name]
    ek, dk = ref.keygen()
    K, c = mine.encaps_internal(ek, bytes(range(32)), name)       # mine encapsulates, ref decapsulates
    ok1 = ref.decaps(dk, c) == K
    K2, c2 = ref.encaps(ek)                                      # ref encapsulates, mine decapsulates
    ok2 = mine.decaps_internal(dk, c2, name) == K2
    return ok1, ok2


def main() -> None:
    if ML_KEM_768 is None:
        print("kyber-py is not installed. Run: pip install kyber-py")
        sys.exit(0)
    d, z, m = bytes(range(32)), bytes(range(32, 64)), bytes(range(64, 96))
    for name in REF:
        res = compare(name, d, z, m)
        print(f"{name}: " + " ".join(f"{k}={'match' if v else 'DIFFER'}" for k, v in res.items()))
    for name in REF:
        a, b = cross_check(name)
        print(f"{name} cross-decapsulation: lab11->ref {a}, ref->lab11 {b}")
    print("All checks passed." if all(all(compare(n, d, z, m).values()) for n in REF) else "MISMATCH FOUND")


if __name__ == "__main__":
    main()
