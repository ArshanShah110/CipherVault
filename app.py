from flask import Flask, jsonify, send_from_directory
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from zkp.tornado import run_full_demo
from zkp.pin_zkp import run_protocol
from zkp.merkle_tree import run_demo

app = Flask(__name__, static_folder="static", static_url_path="")

# ── Serve frontend ──────────────────────────────────────────
@app.route("/")
def index():
    return send_from_directory("static", "index.html")

# ── Q1: Tornado Cash ────────────────────────────────────────
@app.route("/api/tornado", methods=["GET"])
def tornado():
    try:
        result = run_full_demo()
        return jsonify({"success": True, "data": result})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

# ── Q2 Part 1: PIN ZKP ──────────────────────────────────────
@app.route("/api/pin-zkp", methods=["GET"])
def pin_zkp():
    try:
        result = run_protocol(pin=7392, iterations=100)
        return jsonify({"success": True, "data": result})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

# ── Q2 Part 2: Merkle Tree ───────────────────────────────────
@app.route("/api/merkle", methods=["GET"])
def merkle():
    try:
        result = run_demo()
        return jsonify({"success": True, "data": result})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

if __name__ == "__main__":
    print("\n🚀 Server running at: http://localhost:5000\n")
    app.run(debug=True, port=5000)