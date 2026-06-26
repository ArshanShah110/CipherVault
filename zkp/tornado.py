import hashlib
import secrets

commitment_pool = []
used_nullifiers = set()

def generate_secret():
    return secrets.token_hex(16)

def create_commitment(secret):
    return hashlib.sha256(secret.encode()).hexdigest()

def deposit(user_name, secret):
    commitment = create_commitment(secret)
    nullifier = hashlib.sha256((secret + "nullifier").encode()).hexdigest()
    commitment_pool.append(commitment)
    return {
        "user": user_name,
        "secret_preview": secret[:10] + "...",
        "commitment": commitment[:20] + "...",
        "nullifier": nullifier[:20] + "...",
        "pool_size": len(commitment_pool)
    }

def generate_proof(secret):
    commitment = create_commitment(secret)
    return {"commitment": commitment, "proof_valid": commitment in commitment_pool}

def verify_proof(proof, nullifier):
    if not proof["proof_valid"]:
        return False, "Commitment not found in pool"
    if nullifier in used_nullifiers:
        return False, "DOUBLE SPEND DETECTED — Nullifier already used"
    used_nullifiers.add(nullifier)
    return True, "Proof verified! Withdrawal successful"

def withdraw(user_name, secret):
    nullifier = hashlib.sha256((secret + "nullifier").encode()).hexdigest()
    proof = generate_proof(secret)
    is_valid, message = verify_proof(proof, nullifier)
    return {
        "user": user_name,
        "commitment": proof["commitment"][:20] + "...",
        "nullifier": nullifier[:20] + "...",
        "success": is_valid,
        "message": message
    }

def run_full_demo():
    commitment_pool.clear()
    used_nullifiers.clear()
    users = {"Alice": generate_secret(), "Bob": generate_secret(), "Charlie": generate_secret()}
    nullifiers = {}
    deposits = []
    for name, secret in users.items():
        result = deposit(name, secret)
        nullifiers[name] = hashlib.sha256((secret + "nullifier").encode()).hexdigest()
        deposits.append(result)

    pool = [c[:25] + "..." for c in commitment_pool]

    withdrawals = []
    for name, secret in users.items():
        withdrawals.append(withdraw(name, secret))

    # Double spend attempt
    alice_secret = list(users.values())[0]
    double_spend = withdraw("Alice (2nd attempt)", alice_secret)

    # Fake attack
    fake_secret = "fake_secret_attack"
    fake = withdraw("Attacker", fake_secret)

    return {
        "deposits": deposits,
        "pool": pool,
        "withdrawals": withdrawals,
        "double_spend": double_spend,
        "fake_attack": fake
    }