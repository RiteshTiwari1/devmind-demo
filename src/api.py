from flask import Flask, request, jsonify
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from auth import login, require_auth
from payment import process_payment, get_payment_history

app = Flask(__name__)

limiter = Limiter(get_remote_address, app=app, default_limits=[])

@app.route("/api/login", methods=["POST"])
@limiter.limit("5 per minute")
def login_route():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"error": "Email and password required"}), 400

    token, error = login(email, password)
    if error:
        return jsonify({"error": error}), 401

    return jsonify({"token": token})

@app.route("/api/payment", methods=["POST"])
@require_auth
def payment_route():
    data = request.get_json()
    success, result = process_payment(
        user_id=request.user["user_id"],
        amount=data.get("amount"),
        currency=data.get("currency", "USD"),
        card_number=data.get("card_number"),
    )
    if not success:
        return jsonify({"error": result}), 400
    return jsonify(result)

@app.route("/api/payment/history", methods=["GET"])
@require_auth
def payment_history():
    history = get_payment_history(request.user["user_id"])
    return jsonify(history)

if __name__ == "__main__":
    app.run(debug=True)
