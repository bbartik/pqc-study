"""Lab 24: A timing side channel, simulated, and the constant-time fix.

EDUCATIONAL ONLY. Standard library only. The timing here is COUNTED (loop steps), not measured,
so the lab is deterministic. Python cannot give constant-time guarantees; real code uses
hmac.compare_digest or a vetted constant-time library. Not for production.
Run: python3 lab24_timing_side_channel.py

Learning objectives
  * Explain a timing side channel: running time that depends on a secret leaks it.
  * Recover a secret tag byte by byte using only a "how many steps did that take" oracle.
  * Compare the work with brute force, and see why leaking one byte at a time is catastrophic.
  * Fix it with a comparison whose step count does not depend on the data, and test that property.

Mathematical background
  A naive comparison returns at the first differing byte, so a guess with a correct prefix of
  length j takes j + 1 steps. An attacker tries all 256 values for the next byte, keeps the one
  that takes longest, and moves on. For an L-byte secret this costs at most 256 * L guesses,
  instead of 256^L for blind guessing. The fix compares every byte and combines the differences
  with OR before deciding, so the step count is the same for every input.
  The same principle applies in ML-KEM: the Fujisaki-Okamoto check compares a re-encrypted
  ciphertext with the received one, and that comparison and the choice between the real key and
  the implicit-rejection key must not depend on secret data. Divisions by q have also leaked secrets
  through timing in real implementations (see the references).

Expected output
  secret tag      : c45d6f556356
  naive compare   : recovered c45d6f556356 in 1367 queries; correct: True
  blind guessing would need about 140,737,488,355,328 queries on average
  constant steps  : attack returned 000000000000 after 1536 queries; correct: False
  step counts seen for 1000 random guesses, constant version: [6]
  step counts seen for 1000 random guesses, naive version   : [1, 2]
  length mismatch is rejected up front: (False, 1) (False, 1)

Exercises
  1. Make the secret 16 bytes long. How many oracle queries does the attack need, and how many would blind guessing need?
  2. recover_secret keeps the candidate with the most steps. If the oracle added random noise of plus or minus
     one step, how would you adapt the attack? (Hint: repeat each query and average.)
  3. Why does a constant step count not by itself guarantee constant time on real hardware (think of caches and branch prediction)?
"""
import random


def naive_equal(a: bytes, b: bytes):
    """Return (equal, steps). Stops at the first mismatch, so steps leak the matching prefix length."""
    steps = 0
    if len(a) != len(b):
        return False, 1
    for x, y in zip(a, b):
        steps += 1
        if x != y:
            return False, steps
    return True, steps


def constant_steps_equal(a: bytes, b: bytes):
    """Return (equal, steps). Always examines every byte and ORs the differences."""
    if len(a) != len(b):
        return False, 1
    diff, steps = 0, 0
    for x, y in zip(a, b):
        steps += 1
        diff |= x ^ y
    return diff == 0, steps


def recover_secret(oracle, length: int):
    """Recover the secret using only the step counts of the oracle. Return (guess, queries)."""
    known = b""
    queries = 0
    for pos in range(length):
        best, best_steps = 0, -1
        for cand in range(256):
            guess = known + bytes([cand]) + bytes(length - pos - 1)
            ok, steps = oracle(guess)
            queries += 1
            if ok:
                return guess, queries
            if steps > best_steps:
                best, best_steps = cand, steps
        known += bytes([best])
    return known, queries


def main() -> None:
    rng = random.Random(24)
    secret = bytes(rng.randrange(256) for _ in range(6))
    print("secret tag      :", secret.hex())
    guess, q = recover_secret(lambda g: naive_equal(secret, g), len(secret))
    print(f"naive compare   : recovered {guess.hex()} in {q} queries; correct: {guess == secret}")
    print(f"blind guessing would need about {256 ** len(secret) // 2:,} queries on average")
    guess2, q2 = recover_secret(lambda g: constant_steps_equal(secret, g), len(secret))
    print(f"constant steps  : attack returned {guess2.hex()} after {q2} queries; correct: {guess2 == secret}")
    counts = {constant_steps_equal(secret, bytes(rng.randrange(256) for _ in range(6)))[1] for _ in range(1000)}
    print(f"step counts seen for 1000 random guesses, constant version: {sorted(counts)}")
    counts = {naive_equal(secret, bytes(rng.randrange(256) for _ in range(6)))[1] for _ in range(1000)}
    print(f"step counts seen for 1000 random guesses, naive version   : {sorted(counts)}")
    print("length mismatch is rejected up front:", naive_equal(b"ab", b"abc"), constant_steps_equal(b"ab", b"abc"))


if __name__ == "__main__":
    main()
