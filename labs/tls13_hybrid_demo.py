"""
TLS 1.3 hybrid key exchange demo: X25519MLKEM768 (code point 0x11EC).

Wire format follows draft-ietf-tls-ecdhe-mlkem (see docs/pqc-study-guide.md, section 9):
  client key_share = ML-KEM-768 encapsulation key (1184) || X25519 public key (32)   = 1216 bytes
  server key_share = ML-KEM-768 ciphertext        (1088) || X25519 public key (32)   = 1120 bytes
  shared secret    = ML-KEM shared secret (32)    || X25519 shared secret (32)       = 64 bytes
Note the ML-KEM part comes FIRST for this group, even though the name lists X25519 first.
(The NIST-curve groups, SecP256r1MLKEM768 and SecP384r1MLKEM1024, put the ECDHE part first.)

This is a teaching model of the key exchange and the start of the key schedule only.
It is not a TLS implementation: no record layer, no certificates, no transcript of real messages.

Requires: pip install kyber-py cryptography
"""
import hashlib
import hmac

from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey
from kyber_py.ml_kem import ML_KEM_768

Q = 3329            # ML-KEM modulus
K = 3               # module rank for ML-KEM-768
EK_LEN, CT_LEN, X_LEN = 1184, 1088, 32


def ek_check(ek: bytes) -> None:
    """FIPS 203 encapsulation key check: length, and every 12-bit coefficient < q."""
    if len(ek) != EK_LEN:
        raise ValueError("illegal_parameter: wrong encapsulation key length")
    t_hat = ek[: 384 * K]
    for i in range(0, len(t_hat), 3):
        b0, b1, b2 = t_hat[i], t_hat[i + 1], t_hat[i + 2]
        c0 = b0 | ((b1 & 0x0F) << 8)
        c1 = (b1 >> 4) | (b2 << 4)
        if c0 >= Q or c1 >= Q:
            raise ValueError("illegal_parameter: encapsulation key not reduced mod q")


def hkdf_extract(salt: bytes, ikm: bytes) -> bytes:
    return hmac.new(salt, ikm, hashlib.sha256).digest()


def hkdf_expand_label(secret: bytes, label: str, context: bytes, length: int) -> bytes:
    full = b"tls13 " + label.encode()
    info = length.to_bytes(2, "big") + bytes([len(full)]) + full + bytes([len(context)]) + context
    out, t, i = b"", b"", 1
    while len(out) < length:
        t = hmac.new(secret, t + info + bytes([i]), hashlib.sha256).digest()
        out += t
        i += 1
    return out[:length]


def main() -> None:
    # --- Client: ClientHello key_share -------------------------------------------------
    c_x_priv = X25519PrivateKey.generate()
    c_x_pub = c_x_priv.public_key().public_bytes_raw()
    ek, dk = ML_KEM_768.keygen()
    client_share = ek + c_x_pub                                   # ML-KEM first
    print(f"ClientHello key_share : {len(client_share)} bytes (ek {len(ek)} + x25519 {len(c_x_pub)})")

    # --- Server: validate, encapsulate, ServerHello key_share ---------------------------
    s_ek, s_x_in = client_share[:EK_LEN], client_share[EK_LEN:]
    ek_check(s_ek)                                                # MUST, per the draft
    s_x_priv = X25519PrivateKey.generate()
    s_x_pub = s_x_priv.public_key().public_bytes_raw()
    s_mlkem_ss, ct = ML_KEM_768.encaps(s_ek)
    s_x_ss = s_x_priv.exchange(X25519PublicKey.from_public_bytes(s_x_in))
    if s_x_ss == b"\x00" * 32:
        raise ValueError("illegal_parameter: all-zero X25519 secret")
    server_share = ct + s_x_pub                                   # ML-KEM first
    server_secret = s_mlkem_ss + s_x_ss                           # ML-KEM first
    print(f"ServerHello key_share : {len(server_share)} bytes (ct {len(ct)} + x25519 {len(s_x_pub)})")

    # --- Client: check lengths, decapsulate, derive ------------------------------------
    c_ct, c_x_in = server_share[:CT_LEN], server_share[CT_LEN:]
    if len(c_ct) != CT_LEN or len(c_x_in) != X_LEN:
        raise ValueError("illegal_parameter: bad server key_share length")
    c_mlkem_ss = ML_KEM_768.decaps(dk, c_ct)
    c_x_ss = c_x_priv.exchange(X25519PublicKey.from_public_bytes(c_x_in))
    client_secret = c_mlkem_ss + c_x_ss

    assert client_secret == server_secret and len(client_secret) == 64
    print(f"Hybrid secret agrees  : {len(client_secret)} bytes, {client_secret.hex()[:32]}...")

    # --- Key schedule start (RFC 8446 section 7.1), no PSK ------------------------------
    zeros = b"\x00" * 32
    early = hkdf_extract(zeros, zeros)
    derived = hkdf_expand_label(early, "derived", hashlib.sha256(b"").digest(), 32)
    handshake_secret = hkdf_extract(derived, client_secret)
    th = hashlib.sha256(client_share + server_share).digest()     # stand-in for the real transcript
    print("client hs traffic     :", hkdf_expand_label(handshake_secret, "c hs traffic", th, 32).hex()[:32], "...")
    print("server hs traffic     :", hkdf_expand_label(handshake_secret, "s hs traffic", th, 32).hex()[:32], "...")

    # --- Negative test: implicit rejection ----------------------------------------------
    bad = bytearray(c_ct)
    bad[0] ^= 1
    rejected = ML_KEM_768.decaps(dk, bytes(bad))
    print("Tampered ciphertext   : decaps returns a different secret ->", rejected != c_mlkem_ss)
    print("                        (no error is raised; the handshake would fail at Finished)")

    # --- Negative test: encapsulation key check ----------------------------------------
    try:
        ek_check(b"\xff" * EK_LEN)
    except ValueError as e:
        print("Bad ek rejected       :", e)


if __name__ == "__main__":
    main()
