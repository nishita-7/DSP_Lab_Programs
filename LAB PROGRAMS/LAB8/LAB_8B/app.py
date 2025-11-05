from flask import Flask, request, jsonify, render_template, redirect, url_for, flash, session
import jwt
import datetime
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash

# For signature verification
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.serialization import load_pem_public_key
import base64

# --- Config ---
JWT_SECRET = "change_this_super_secret_in_prod"
JWT_ALGO = "HS256"
JWT_EXP_MINUTES = 60

app = Flask(__name__)
app.secret_key = "another_secret_key_for_session"

# In-memory user store
USERS = {
    "admin": {"password_hash": generate_password_hash("adminpass"), "role": "admin"},
}

# ---------- JWT utils ----------
def create_token(username: str, role: str):
    payload = {"sub": username, "role": role, "exp": datetime.datetime.utcnow() + datetime.timedelta(minutes=JWT_EXP_MINUTES)}
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGO)

def decode_token(token: str):
    return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGO])

def auth_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        token = session.get("token")
        if not token:
            flash("Login required", "warning")
            return redirect(url_for("login_page"))
        try:
            payload = decode_token(token)
            request.user = payload
        except:
            flash("Session expired or invalid", "danger")
            return redirect(url_for("login_page"))
        return f(*args, **kwargs)
    return wrapper

def role_required(role):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if not getattr(request, "user", None) or request.user.get("role") != role:
                flash("Forbidden - insufficient role", "danger")
                return redirect(url_for("index"))
            return f(*args, **kwargs)
        return wrapper
    return decorator

# ---------- API Endpoints ----------
@app.route("/register", methods=["POST"])
def register_api():
    data = request.json or {}
    username = data.get("username"); password = data.get("password")
    if not username or not password: return jsonify({"error":"username and password required"}), 400
    if username in USERS: return jsonify({"error":"user exists"}), 400
    USERS[username] = {"password_hash": generate_password_hash(password), "role": "user"}
    return jsonify({"ok":True})

@app.route("/login", methods=["POST"])
def login_api():
    data = request.json or {}
    username = data.get("username"); password = data.get("password")
    user = USERS.get(username)
    if not user or not check_password_hash(user["password_hash"], password):
        return jsonify({"error":"invalid credentials"}), 401
    token = create_token(username, user["role"])
    return jsonify({"access_token": token})

@app.route("/profile")
@auth_required
def profile_api():
    return jsonify({"username": request.user["sub"], "role": request.user["role"]})

@app.route("/admin")
@auth_required
@role_required("admin")
def admin_api():
    return jsonify({"msg":"Welcome, admin!"})

# ---------- UI Routes ----------
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/register_page", methods=["GET", "POST"])
def register_page():
    if request.method == "POST":
        username = request.form.get("username"); password = request.form.get("password")
        if not username or not password:
            flash("Fill all fields", "warning")
            return redirect(url_for("register_page"))
        if username in USERS:
            flash("User already exists", "danger")
            return redirect(url_for("register_page"))
        USERS[username] = {"password_hash": generate_password_hash(password), "role": "user"}
        flash("Registered successfully. Login now!", "success")
        return redirect(url_for("login_page"))
    return render_template("register.html")

@app.route("/login_page", methods=["GET", "POST"])
def login_page():
    if request.method == "POST":
        username = request.form.get("username"); password = request.form.get("password")
        user = USERS.get(username)
        if not user or not check_password_hash(user["password_hash"], password):
            flash("Invalid credentials", "danger")
            return redirect(url_for("login_page"))
        token = create_token(username, user["role"])
        session["token"] = token
        flash(f"Welcome {username}", "success")
        return redirect(url_for("profile_page"))
    return render_template("login.html")

@app.route("/profile_page")
@auth_required
def profile_page():
    return render_template("profile.html", user=request.user)

@app.route("/admin_page")
@auth_required
@role_required("admin")
def admin_page():
    return render_template("admin.html", user=request.user)

if __name__ == "__main__":
    app.run(debug=True, port=5000)
