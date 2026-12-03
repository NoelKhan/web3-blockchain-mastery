import random

# Blockchain Mastery: Zero Knowledge Proof (Interactive)
# Concepts: ZKP, Interactive Proof System, "Ali Baba's Cave" Analogy

# Scenario: Peggy (Prover) wants to prove to Victor (Verifier) that she knows
# the secret password 'x' such that y = g^x mod p, without revealing 'x'.
# This is the Schnorr Identification Protocol (simplified).


class ZKProver:
    def __init__(self, p, g, x):
        self.p = p
        self.g = g
        self.x = x  # Secret
        self.y = pow(g, x, p)  # Public Key
        self.r = 0  # Random nonce

    def commit(self):
        # 1. Choose random r
        self.r = random.randint(1, self.p - 2)
        # 2. Calculate commitment t = g^r mod p
        t = pow(self.g, self.r, self.p)
        return t

    def respond(self, c):
        # 3. Calculate response s = r + c * x mod (p-1)
        # Note: Exponent arithmetic is mod p-1
        s = (self.r + c * self.x) % (self.p - 1)
        return s


class ZKVerifier:
    def __init__(self, p, g, y):
        self.p = p
        self.g = g
        self.y = y  # Prover's Public Key

    def challenge(self):
        # 2. Send random challenge c
        return random.randint(0, 2**10)  # Small challenge for demo

    def verify(self, t, c, s):
        # 4. Verify: g^s == t * y^c mod p
        lhs = pow(self.g, s, self.p)
        rhs = (t * pow(self.y, c, self.p)) % self.p

        print(f"[Verify] LHS (g^s): {lhs}")
        print(f"[Verify] RHS (t*y^c): {rhs}")
        return lhs == rhs


def cheating_round(p, g, y, verifier):
    """A prover without x guesses the challenge c' in advance and forges t = g^s * y^-c'.

    The forgery passes only if the verifier happens to pick c == c', so it fails
    almost every time: that is the protocol's soundness.
    """
    guess = random.randint(0, 2**10)
    s = random.randint(1, p - 2)
    t = (pow(g, s, p) * pow(y, -guess, p)) % p
    c = verifier.challenge()
    return pow(g, s, p) == (t * pow(y, c, p)) % p


if __name__ == "__main__":
    print("--- Blockchain Mastery: Zero Knowledge Proof (Schnorr) ---")
    random.seed(7)  # repeatable output

    # Public Parameters (Prime p, Generator g)
    # In reality, these are large primes.
    p = 49157
    g = 2

    # Secret (Password)
    secret_x = 12345

    # Setup
    prover = ZKProver(p, g, secret_x)
    verifier = ZKVerifier(p, g, prover.y)

    print(f"Public Key (y): {prover.y}")

    # Protocol Execution
    print("\nStep 1: Commitment")
    t = prover.commit()
    print(f"Prover sends t: {t}")

    print("\nStep 2: Challenge")
    c = verifier.challenge()
    print(f"Verifier sends c: {c}")

    print("\nStep 3: Response")
    s = prover.respond(c)
    print(f"Prover sends s: {s}")

    print("\nStep 4: Verification")
    result = verifier.verify(t, c, s)

    if not result:
        raise SystemExit("[FAIL] Verification failed for an honest prover")
    print("\n[SUCCESS] Proof Verified! Peggy knows x.")

    # Soundness: a prover who doesn't know x must guess the challenge (1 in 1025)
    rounds = 200
    cheats = sum(cheating_round(p, g, prover.y, verifier) for _ in range(rounds))
    print(f"\nCheating prover (no x) passed {cheats} of {rounds} rounds")
    if cheats > 5:
        raise SystemExit("[FAIL] A prover without the secret passed too often")
