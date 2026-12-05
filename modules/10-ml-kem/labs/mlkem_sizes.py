"""Print real ML-KEM key/ciphertext sizes and rough timing for each parameter set.

Requires: pip install kyber-py
Timing uses a pure-Python implementation and is far slower than production C or assembly;
use it for relative comparisons only, never for capacity planning.
"""
import time

from kyber_py.ml_kem import ML_KEM_512, ML_KEM_768, ML_KEM_1024

print(f"{'set':12} {'ek':>6} {'dk':>6} {'ct':>6} {'ss':>4}  {'keygen ms':>10} {'encaps ms':>10} {'decaps ms':>10}")
for name, kem in (("ML-KEM-512", ML_KEM_512), ("ML-KEM-768", ML_KEM_768), ("ML-KEM-1024", ML_KEM_1024)):
    t = time.perf_counter(); ek, dk = kem.keygen(); t1 = time.perf_counter() - t
    t = time.perf_counter(); ss, ct = kem.encaps(ek); t2 = time.perf_counter() - t
    t = time.perf_counter(); ss2 = kem.decaps(dk, ct); t3 = time.perf_counter() - t
    assert ss == ss2
    print(f"{name:12} {len(ek):6} {len(dk):6} {len(ct):6} {len(ss):4}  {t1*1e3:10.1f} {t2*1e3:10.1f} {t3*1e3:10.1f}")
