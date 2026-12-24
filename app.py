import os
from flask import Flask, request, jsonify, send_from_directory
from analyzer import analyze
from collector import validate_multiplier
import supabase_client as db

app = Flask(__name__, static_folder=None)

@app.get("/")
def home():
    return send_from_directory(".", "index.html")

@app.get("/<name>")
def assets(name):
    if name not in ("style.css", "script.js"):
        return "Not found", 404
    return send_from_directory(".", name)

@app.route("/api/rounds", methods=["GET", "POST"])
def rounds():
    # Private deployment: require an application token for all data access.
    import hmac
    token = os.environ.get("APP_TOKEN", "")
    if not token or not hmac.compare_digest(request.headers.get("Authorization", ""), "Bearer " + token):
        return jsonify(error="Unauthorized"), 401
    try:
        if request.method == "POST":
            value = validate_multiplier((request.get_json(silent=True) or {}).get("multiplier"))
            return jsonify(db.request("aviator_rounds", {"multiplier": value})), 201
        rows = db.request("aviator_rounds?select=multiplier,created_at&order=created_at.desc&limit=1000")
        return jsonify(rounds=rows, statistics=analyze([r["multiplier"] for r in rows]))
    except (ValueError, TypeError):
        return jsonify(error="Invalid multiplier"), 400
    except Exception:
        return jsonify(error="Database unavailable; check server configuration"), 503

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
