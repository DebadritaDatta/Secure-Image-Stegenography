# app.py
import os
from uuid import uuid4
import sqlite3
from functools import wraps
import time

from flask import (
    Flask, render_template, request, send_file,
    redirect, url_for, flash, session, after_this_request
)

from crypto_utils import (
    generate_aes_key,
    aes_encrypt,
    aes_decrypt,
    password_encrypt,
    password_decrypt,
)

from PIL import Image
from werkzeug.security import generate_password_hash, check_password_hash
from rsa_utils import load_keys, rsa_encrypt_key, rsa_decrypt_key
from stego_utils import embed_bytes_in_image, extract_bytes_from_image
from werkzeug.utils import secure_filename

from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime, timedelta


app = Flask(__name__)

# SECRET KEY
app.secret_key = "CHANGE_THIS_TO_A_LONG_RANDOM_SECRET_32+_CHARS"

# SESSION SECURITY
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = False
app.permanent_session_lifetime = timedelta(minutes=30)

# FOLDERS
UPLOAD_FOLDER = "uploads"
LOG_FOLDER = "logs"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(LOG_FOLDER, exist_ok=True)

LOG_PATH = os.path.join(LOG_FOLDER, "cleanup.log")
DB_PATH = "users.db"

# Load RSA keys
private_key, public_key = load_keys()


# ======================================================
# CLEANUP
# ======================================================
def cleanup_uploads(hours=24):
    now = time.time()
    cutoff = now - (hours * 3600)

    with open(LOG_PATH, "a") as log:
        for filename in os.listdir(UPLOAD_FOLDER):
            path = os.path.join(UPLOAD_FOLDER, filename)

            if os.path.isfile(path) and os.path.getmtime(path) < cutoff:
                os.remove(path)
                log.write(f"[{datetime.now()}] Deleted: {filename}\n")
                print(f"[CLEANUP] Deleted: {filename}")


# ======================================================
# DB CONNECTION
# ======================================================
def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# ======================================================
# AUTH CHECK
# ======================================================
def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "user" not in session:
            flash("You must log in first.")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return wrapper


# ======================================================
# ROUTES
# ======================================================
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if not username or not password:
            flash("Username and password required.")
            return redirect(url_for("register"))

        hashed_pw = generate_password_hash(
            password, method="pbkdf2:sha256", salt_length=16
        )

        conn = get_db_connection()
        try:
            conn.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, hashed_pw)
            )
            conn.commit()
            flash("Registered successfully.")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash("Username already exists.")
            return redirect(url_for("register"))
        finally:
            conn.close()

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        conn = get_db_connection()
        user = conn.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()
        conn.close()

        if user and check_password_hash(user["password"], password):
            session.permanent = True
            session["user"] = user["username"]
            flash("Logged in.")
            return redirect(url_for("index"))

        flash("Invalid username or password.")
        return redirect(url_for("login"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop("user", None)
    flash("Logged out.")
    return redirect(url_for("login"))


# ======================================================
# ENCODE
# ======================================================
# ======================================================
# ENCODE
# ======================================================
@app.route("/encode", methods=["GET", "POST"])
@login_required
def encode():
    message_text = None  # local message for UI, avoids flash issues

    if request.method == "POST":
        img = request.files.get("image")
        message = request.form.get("message", "")
        key_password = request.form.get("key_password", "")

        if not img or not message or not key_password:
            message_text = "Provide image, message, and password."
            return render_template("encode.html", message=message_text)

        # ---- ALLOW JPG, PNG, BMP ----
        ext = os.path.splitext(img.filename)[1].lower()
        if ext not in [".png", ".bmp", ".jpg", ".jpeg"]:
            message_text = "Only PNG, BMP, or JPG allowed."
            return render_template("encode.html", message=message_text)

        # Save uploaded file
        filename = f"{uuid4().hex}_{secure_filename(img.filename)}"
        input_path = os.path.join(UPLOAD_FOLDER, filename)
        img.save(input_path)

        # Convert JPG → PNG
        if ext in [".jpg", ".jpeg"]:
            png_path = input_path.replace(ext, ".png")
            Image.open(input_path).convert("RGB").save(png_path, "PNG")
            os.remove(input_path)
            input_path = png_path

        # Validate resolution
        img_w, img_h = Image.open(input_path).size
        if img_w * img_h < 300 * 300:
            message_text = "Image too small. Use at least 300×300."
            return render_template("encode.html", message=message_text)

        try:
            # Encrypt message
            aes_key = generate_aes_key()
            enc_blob = aes_encrypt(message, aes_key)

            # Capacity check
            max_bytes = img_w * img_h * 3 // 8
            if len(enc_blob) + 4 > max_bytes:
                message_text = f"Message too large! Max capacity ≈ {max_bytes - 4} bytes."
                return render_template("encode.html", message=message_text)

            # Embed data
            stego_filename = f"stego_{uuid4().hex}.png"
            stego_path = os.path.join(UPLOAD_FOLDER, stego_filename)
            embed_bytes_in_image(input_path, enc_blob, stego_path)

            # RSA encrypt AES key
            rsa_encrypted_key = rsa_encrypt_key(aes_key, public_key)

            # Password protect key
            protected_key = password_encrypt(rsa_encrypted_key, key_password)

            # Save key file
            key_filename = f"enc_key_{uuid4().hex}.bin"
            with open(os.path.join(UPLOAD_FOLDER, key_filename), "wb") as f:
                f.write(protected_key)

            return render_template(
                "encode_result.html",
                stego_filename=stego_filename,
                key_filename=key_filename,
            )

        except Exception as e:
            message_text = f"Encoding failed: {e}"
            return render_template("encode.html", message=message_text)

    return render_template("encode.html", message=message_text)


# ======================================================
# DOWNLOADS
# ======================================================
@app.route("/download/stego/<filename>")
@login_required
def download_stego(filename):
    return send_file(
        os.path.join(UPLOAD_FOLDER, filename),
        as_attachment=True,
        download_name="stego.png"
    )


@app.route("/download/key/<filename>")
@login_required
def download_key(filename):
    return send_file(
        os.path.join(UPLOAD_FOLDER, filename),
        as_attachment=True,
        download_name="enc_key.bin"
    )


# ======================================================
# DECODE
# ======================================================
@app.route("/decode", methods=["GET", "POST"])
@login_required
def decode():
    if request.method == "POST":
        img = request.files.get("image")
        keyfile = request.files.get("keyfile")
        key_password = request.form.get("key_password")

        if not img or not keyfile or not key_password:
            flash("All fields required.")
            return redirect(url_for("decode"))

        img_filename = secure_filename(img.filename)
        key_filename = secure_filename(keyfile.filename)

        img_path = os.path.join(UPLOAD_FOLDER, img_filename)
        key_path = os.path.join(UPLOAD_FOLDER, key_filename)

        img.save(img_path)
        keyfile.save(key_path)

        try:
            protected_key = open(key_path, "rb").read()
            rsa_encrypted = password_decrypt(protected_key, key_password)

            if rsa_encrypted is None:
                flash("Wrong password.")
                return redirect(url_for("decode"))

            aes_key = rsa_decrypt_key(rsa_encrypted, private_key)
            enc_blob = extract_bytes_from_image(img_path)
            message = aes_decrypt(enc_blob, aes_key)

            return render_template("decrypted.html", decrypted=message)

        except Exception as e:
            flash(f"Decoding failed: {e}")
            return redirect(url_for("decode"))

    return render_template("decode.html")


# ======================================================
# MAIN
# ======================================================
if __name__ == "__main__":
    scheduler = BackgroundScheduler()
    scheduler.add_job(lambda: cleanup_uploads(24), "interval", hours=1)
    scheduler.start()

    cleanup_uploads(24)  # initial cleanup

    app.run(debug=True)
