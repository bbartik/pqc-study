"""Lab 15: Hash-based signatures from scratch: WOTS+ style chains and a Merkle tree.

EDUCATIONAL ONLY. NOT SLH-DSA (FIPS 205). NOT FOR PRODUCTION. Standard library only.

Learning objectives
  * Build a one-time signature from nothing but a hash function (Winternitz chains).
  * See what the checksum is for.
  * Combine 8 one-time keys under one public key with a Merkle tree.
  * See why reusing a one-time key breaks security, and compute the SLH-DSA sizes.

Mathematical background
  Winternitz one-time signature (WOTS) with n = 16-byte hashes and base w = 16.
  Secret key: 35 random values. Public key: each value hashed 15 times (a chain).
  To sign, hash the message to 128 bits and read it as 32 base-16 digits d_i. Reveal the
  value at step d_i of chain i. A verifier hashes the rest of the way (15 - d_i more steps)
  and compares with the public chain end. A forger who sees one signature can only walk
  chains forward, so can only reach digits that are larger. The checksum (sum of 15 - d_i,
  written as three more digits) makes that impossible: raising any message digit lowers the
  checksum, which would need a lower checksum digit, which would mean walking backward.
  Merkle tree: 8 one-time public keys are the leaves; the root is the one public key. A
  signature carries the leaf index, the WOTS signature and the sibling hashes up the tree.
  Each leaf may be used exactly once, so the signer keeps state. SLH-DSA (FIPS 205) removes
  the state by making the tree enormous and picking a leaf from the message hash, and it
  signs the message digest with FORS rather than WOTS+ at the bottom. It also adds tweakable
  address fields and uses a hypertree of d layers. None of that is built here.
  Simplifications: no address structure beyond a counter, no randomizer, no FORS.

Expected output
  root (public key): e1ddf41a43e6e4f9509bbb501a78b889
  digits of message: [5, 1, 9, 0, 0, 8, 6, 13, 9, 5, 6, 0, 6, 15, 13, 1, 12, 0, 13, 2, 3, 5, 1, 0, 12, 12, 11, 6, 8, 11, 7, 9, 1, 0, 15]
  signature uses leaf 0: 35 chain values + 3 sibling hashes = 608 bytes
  verify(original): True
  verify(altered message): False
  hashes to sign or verify one WOTS signature: at most 525 per operation
  -- reusing one leaf --
  after 1 signature, forgeable fraction of random messages: 0.0000
  after 2 signatures on the same leaf: 0.0000
  after 4 signatures on the same leaf: 0.0023
  after 8 signatures on the same leaf: 0.0437
  forged a signature for b'transfer all funds #29': True
  -- FIPS 205 sizes from the formula (1 + k(1+a) + h + d(2n+3)) * n --
  SLH-DSA-128s: public key 32 B, signature 7,856 B
  SLH-DSA-128f: public key 32 B, signature 17,088 B
  SLH-DSA-192s: public key 48 B, signature 16,224 B
  SLH-DSA-192f: public key 48 B, signature 35,664 B
  SLH-DSA-256s: public key 64 B, signature 29,792 B
  SLH-DSA-256f: public key 64 B, signature 49,856 B

Exercises
  1. Take the example message's digits. Raise any single message digit by one. Show that at
     least one checksum digit then goes down, so the single signature cannot be extended.
  2. Change W to 4 (digits of 2 bits). How do the signature size and hash count change?
  3. Compute the SLH-DSA-192s signature size by hand from the formula in sizes().
"""
import hashlib

N_BYTES = 16
W = 16
LEN1 = 32
LEN2 = 3
LEN = LEN1 + LEN2
TREE_HEIGHT = 3


def H(*parts: bytes) -> bytes:
    return hashlib.sha256(b"".join(parts)).digest()[:N_BYTES]


def adrs(leaf: int, chain: int, step: int) -> bytes:
    return bytes([leaf, chain, step])


def chain(seed: bytes, leaf: int, i: int, x: bytes, start: int, steps: int) -> bytes:
    """Apply the chain function `steps` times beginning at position `start`."""
    for s in range(start, start + steps):
        x = H(seed, adrs(leaf, i, s), x)
    return x


def message_digits(msg: bytes):
    """32 base-16 digits of a 128-bit digest, plus 3 checksum digits."""
    digest = hashlib.sha256(msg).digest()[:N_BYTES]
    d = []
    for b in digest:
        d += [b >> 4, b & 15]
    csum = sum(W - 1 - x for x in d)
    d += [(csum >> 8) & 15, (csum >> 4) & 15, csum & 15]
    return d


def sk_value(sk_seed: bytes, leaf: int, i: int) -> bytes:
    return H(b"sk", sk_seed, bytes([leaf, i]))


def wots_pk(seed, sk_seed, leaf):
    ends = [chain(seed, leaf, i, sk_value(sk_seed, leaf, i), 0, W - 1) for i in range(LEN)]
    return H(seed, b"pk", bytes([leaf]), *ends)


def wots_sign(seed, sk_seed, leaf, msg):
    d = message_digits(msg)
    return [chain(seed, leaf, i, sk_value(sk_seed, leaf, i), 0, d[i]) for i in range(LEN)]


def wots_pk_from_sig(seed, leaf, msg, sig):
    d = message_digits(msg)
    ends = [chain(seed, leaf, i, sig[i], d[i], W - 1 - d[i]) for i in range(LEN)]
    return H(seed, b"pk", bytes([leaf]), *ends)


# ---------- Merkle tree ----------
def node(seed, level, index, left, right):
    return H(seed, b"node", bytes([level, index]), left, right)


def build_tree(seed, sk_seed):
    leaves = [wots_pk(seed, sk_seed, i) for i in range(1 << TREE_HEIGHT)]
    levels = [leaves]
    for lvl in range(TREE_HEIGHT):
        cur = levels[-1]
        levels.append([node(seed, lvl + 1, i, cur[2 * i], cur[2 * i + 1]) for i in range(len(cur) // 2)])
    return levels


def auth_path(levels, leaf):
    path = []
    idx = leaf
    for lvl in range(TREE_HEIGHT):
        path.append(levels[lvl][idx ^ 1])
        idx >>= 1
    return path


class StatefulSigner:
    """Signs with each leaf at most once. Real deployments must persist this counter safely."""

    def __init__(self, seed: bytes, sk_seed: bytes):
        self.seed, self.sk_seed = seed, sk_seed
        self.levels = build_tree(seed, sk_seed)
        self.root = self.levels[-1][0]
        self.next_leaf = 0

    def sign(self, msg: bytes):
        if self.next_leaf >= 1 << TREE_HEIGHT:
            raise RuntimeError("all one-time keys used")
        leaf = self.next_leaf
        self.next_leaf += 1
        return leaf, wots_sign(self.seed, self.sk_seed, leaf, msg), auth_path(self.levels, leaf)


def verify(seed, root, msg, sig):
    leaf, wsig, path = sig
    cur = wots_pk_from_sig(seed, leaf, msg, wsig)
    idx = leaf
    for lvl in range(TREE_HEIGHT):
        sib = path[lvl]
        left, right = (cur, sib) if idx % 2 == 0 else (sib, cur)
        cur = node(seed, lvl + 1, idx >> 1, left, right)
        idx >>= 1
    return cur == root


# ---------- what key reuse costs ----------
def forge_from_reuse(seed, leaf, known, target_msg):
    """known: list of (msg, wots_sig) from the SAME leaf. Return a forged wots sig or None."""
    td = message_digits(target_msg)
    forged = []
    for i in range(LEN):
        best = None
        for msg, sig in known:
            di = message_digits(msg)[i]
            if di <= td[i] and (best is None or di > best[0]):
                best = (di, sig[i])
        if best is None:
            return None
        forged.append(chain(seed, leaf, i, best[1], best[0], td[i] - best[0]))
    return forged


def forgeable_fraction(seed, leaf, known, trials=3000):
    ok = 0
    for t in range(trials):
        if forge_from_reuse(seed, leaf, known, b"target %d" % t) is not None:
            ok += 1
    return ok / trials


# ---------- FIPS 205 sizes ----------
SLH_PARAMS = {  # name: (n, h, d, a, k)
    "SLH-DSA-128s": (16, 63, 7, 12, 14), "SLH-DSA-128f": (16, 66, 22, 6, 33),
    "SLH-DSA-192s": (24, 63, 7, 14, 17), "SLH-DSA-192f": (24, 66, 22, 8, 33),
    "SLH-DSA-256s": (32, 64, 8, 14, 22), "SLH-DSA-256f": (32, 68, 17, 9, 35),
}


def sizes(name):
    """Return (public key, signature) in bytes. len = 2n + 3 for w = 16."""
    n, h, d, a, k = SLH_PARAMS[name]
    length = 2 * n + 3
    return 2 * n, (1 + k * (1 + a) + h + d * length) * n


def main() -> None:
    seed, sk_seed = b"lab15 public seed", b"lab15 secret seed"
    signer = StatefulSigner(seed, sk_seed)
    print("root (public key):", signer.root.hex())
    msg = b"firmware v2.1 image digest"
    leaf, wsig, path = sig = signer.sign(msg)
    print(f"digits of message: {message_digits(msg)}")
    print(f"signature uses leaf {leaf}: {LEN} chain values + {TREE_HEIGHT} sibling hashes "
          f"= {(LEN + TREE_HEIGHT) * N_BYTES} bytes")
    print("verify(original):", verify(seed, signer.root, msg, sig))
    print("verify(altered message):", verify(seed, signer.root, b"firmware v6.6 image digest", sig))
    print("hashes to sign or verify one WOTS signature: at most", LEN * (W - 1), "per operation")

    print("-- reusing one leaf --")
    known = [(msg, wsig)]
    print(f"after 1 signature, forgeable fraction of random messages: {forgeable_fraction(seed, leaf, known):.4f}")
    for extra in range(1, 8):
        m = b"extra signed message %d" % extra
        known.append((m, wots_sign(seed, sk_seed, leaf, m)))
        if extra in (1, 3, 7):
            print(f"after {len(known)} signatures on the same leaf: {forgeable_fraction(seed, leaf, known):.4f}")
    for t in range(100000):
        target = b"transfer all funds #%d" % t
        forged = forge_from_reuse(seed, leaf, known, target)
        if forged is not None:
            print(f"forged a signature for {target!r}:",
                  verify(seed, signer.root, target, (leaf, forged, path)))
            break

    print("-- FIPS 205 sizes from the formula (1 + k(1+a) + h + d(2n+3)) * n --")
    for name in SLH_PARAMS:
        pk, sig = sizes(name)
        print(f"{name}: public key {pk} B, signature {sig:,} B")


if __name__ == "__main__":
    main()
