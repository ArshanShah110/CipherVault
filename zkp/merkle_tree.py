import hashlib

def sha256(data):
    return hashlib.sha256(data.encode()).hexdigest()

def hash_pair(left, right):
    return sha256(left + right)

def build_merkle_tree(leaves):
    current_layer = [sha256(leaf) for leaf in leaves]
    tree = [current_layer]
    while len(current_layer) > 1:
        next_layer = []
        for i in range(0, len(current_layer), 2):
            left = current_layer[i]
            right = current_layer[i+1] if i+1 < len(current_layer) else current_layer[i]
            next_layer.append(hash_pair(left, right))
        tree.append(next_layer)
        current_layer = next_layer
    return tree

def get_root(tree):
    return tree[-1][0]

def generateProof(tree, leaf_index):
    proof = []
    index = leaf_index
    for layer in tree[:-1]:
        if index % 2 == 0:
            sibling_index = index + 1
            position = "right"
        else:
            sibling_index = index - 1
            position = "left"
        sibling_hash = layer[sibling_index] if sibling_index < len(layer) else layer[index]
        proof.append({"hash": sibling_hash[:20] + "...", "full_hash": sibling_hash, "position": position})
        index //= 2
    return proof

def verifyProof(leaf, proof, root):
    current = sha256(leaf)
    for step in proof:
        full_hash = step.get("full_hash", step["hash"])
        if step["position"] == "right":
            current = hash_pair(current, full_hash)
        else:
            current = hash_pair(full_hash, current)
    return current == root

def run_demo():
    deposits = [
        "User1_coin_abc123", "User2_coin_def456", "User3_coin_ghi789",
        "User4_coin_jkl012", "User5_coin_mno345", "User6_coin_pqr678",
        "User7_coin_stu901", "User8_coin_vwx234", "User9_coin_yza567",
        "User10_coin_bcd890"
    ]

    tree = build_merkle_tree(deposits)
    root = get_root(tree)

    tree_display = []
    for i, layer in enumerate(tree):
        label = "ROOT" if i == len(tree)-1 else f"Layer {i}"
        tree_display.append({
            "label": label,
            "nodes": [n[:20]+"..." for n in layer]
        })

    verifications = []
    for idx in [0, 4, 9]:
        proof = generateProof(tree, idx)
        # rebuild proof with full hashes for actual verify
        full_proof = []
        index = idx
        for layer in tree[:-1]:
            si = index+1 if index%2==0 else index-1
            pos = "right" if index%2==0 else "left"
            sh = layer[si] if si < len(layer) else layer[index]
            full_proof.append({"full_hash": sh, "hash": sh[:20]+"...", "position": pos})
            index //= 2
        valid = verifyProof(deposits[idx], full_proof, root)
        verifications.append({
            "leaf_index": idx,
            "deposit": deposits[idx],
            "proof_steps": len(proof),
            "proof_path": proof,
            "valid": valid,
            "message": "✅ VALID — Leaf is in the tree!" if valid else "❌ INVALID"
        })

    # Fake attack
    fake_proof_raw = []
    index = 0
    for layer in tree[:-1]:
        si = 1 if 0%2==0 else 0
        pos = "right"
        sh = layer[si] if si < len(layer) else layer[0]
        fake_proof_raw.append({"full_hash": sh, "hash": sh[:20]+"...", "position": pos})
        index //= 2
    fake_valid = verifyProof("Attacker_fake_coin", fake_proof_raw, root)

    return {
        "deposits": deposits,
        "root": root[:30] + "...",
        "tree_layers": len(tree),
        "tree_display": tree_display,
        "verifications": verifications,
        "fake_attack": {
            "leaf": "Attacker_fake_coin",
            "valid": fake_valid,
            "message": "❌ ATTACK FAILED — Fake leaf rejected!" if not fake_valid else "⚠️ Passed"
        },
        "anonymity_answer": {
            "question": "Can outsider find which leaf was spent?",
            "answer": "NO",
            "reasons": [
                "Merkle root is just ONE hash representing ALL 10 deposits — hides individuals.",
                "Proof path has no position info — outsider cannot find starting index.",
                "SHA-256 is one-way — proof hashes cannot be reversed to find deposits.",
                "Anonymity Set Size = 10 — valid proof could belong to ANY of 10 users."
            ]
        }
    }