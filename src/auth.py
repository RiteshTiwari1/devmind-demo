import re
import jwt
import datetime
from functools import wraps
from flask import request, jsonify

SECRET_KEY = "hardcoded-secret-123"  # bug: should be env var

def validate_email(email):
    # bug: regex doesn't handle +, ., special chars properly
    pattern = r'^[a-z+]+@[a-z]+\.[a-z]+$'
    return re.match(pattern, email) is not None

def generate_token(user_id, email):
    payload = {
        "user_id": user_id,
        "email": email,
        "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=1)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")

def login(email, password):
    if not validate_email(email):
        return None, "Invalid email format"

    # bug: no password hashing, plain text comparison
    user = get_user_by_email(email)
    if not user or user["password"] != password:
        return None, "Invalid credentials"

    token = generate_token(user["id"], email)
    return token, None

def get_user_by_email(email):
    # mock database
    users = {
        "admin@example.com": {"id": 1, "password": "admin123"},
        "user@example.com": {"id": 2, "password": "pass456"},
    }
    return users.get(email)

def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
        if not token:
            return jsonify({"error": "No token"}), 401
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
            request.user = payload
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token expired"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid token"}), 401
        return f(*args, **kwargs)
    return decorated
