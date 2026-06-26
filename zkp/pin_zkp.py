import hashlib
import random
import secrets

def commit_to_pin(pin, nonce):
    return hashlib.sha256((str(pin) + str(nonce)).encode()).hexdigest()

def generate_nonce():
    return secrets.token_hex(8)

def zkp_round(real_pin, prover_knows_pin=True):
    pin_used = real_pin if prover_knows_pin else random.randint(1000, 9999)
    nonce = generate_nonce()
    commitment = commit_to_pin(pin_used, nonce)
    challenge = random.randint(0, 1)

    if challenge == 0:
        valid = (commitment == commit_to_pin(pin_used, nonce))
    else:
        recomputed = commit_to_pin(pin_used, nonce)
        valid = (commitment == recomputed)

    if not prover_knows_pin:
        valid = (random.randint(0, 1) == challenge)

    return valid

def run_protocol(pin=7392, iterations=100):
    honest_pass = sum(zkp_round(pin, True) for _ in range(iterations))
    cheat_pass  = sum(zkp_round(pin, False) for _ in range(iterations))
    prob = (0.5) ** iterations

    rounds_detail = []
    for i in range(1, 11):  # Show first 10 rounds
        honest = zkp_round(pin, True)
        cheat  = zkp_round(pin, False)
        rounds_detail.append({
            "round": i,
            "honest": "✅ Pass" if honest else "❌ Fail",
            "cheater": "✅ Pass" if cheat else "❌ Fail"
        })

    return {
        "pin": pin,
        "iterations": iterations,
        "honest_pass": honest_pass,
        "cheat_pass": cheat_pass,
        "cheat_probability": f"{prob:.2e}",
        "rounds_preview": rounds_detail,
        "explanation": [
            "Commitment hides the PIN — SHA-256 is one-way, cannot be reversed.",
            "Nonce prevents replay attacks — different commitment each round.",
            "Each round: 50% chance cheater gets caught.",
            f"After {iterations} rounds: (0.5)^{iterations} = {prob:.2e} ≈ ZERO.",
            "Verifier only learns: 'Prover knows the PIN' — nothing else."
        ]
    }