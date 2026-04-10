import os
import re
import sqlite3
from datetime import datetime, timedelta
from functools import wraps

from flask import (
    Flask,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, "customers.db")

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-secret-change-me")
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    PERMANENT_SESSION_LIFETIME=timedelta(minutes=30),
)

ADMIN_USER = os.getenv("ADMIN_USER", "Homefour4")
ADMIN_PASS = os.getenv("ADMIN_PASS", "love123Pi")
FACEBOOK_PIXEL_ID = os.getenv("FACEBOOK_PIXEL_ID", "")
GA_ID = os.getenv("GA_ID", "")


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fullname TEXT NOT NULL,
                phone TEXT NOT NULL,
                email TEXT NOT NULL,
                customer_type TEXT NOT NULL,
                note TEXT,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def is_safe_redirect_url(target: str) -> bool:
    return bool(target and target.startswith("/"))


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("admin_logged_in"):
            flash("กรุณาเข้าสู่ระบบก่อน", "error")
            next_path = request.path
            return redirect(url_for("admin_login", next=next_path))
        return view(*args, **kwargs)

    return wrapped


def valid_email(value: str) -> bool:
    return bool(re.match(r"^[^\s@]+@[^\s@]+\.[^\s@]+$", value or ""))


def valid_phone(value: str) -> bool:
    digits = re.sub(r"\D", "", value or "")
    return 8 <= len(digits) <= 15


@app.context_processor
def inject_globals():
    return {
        "facebook_pixel_id": FACEBOOK_PIXEL_ID,
        "ga_id": GA_ID,
        "year": datetime.now().year,
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/submit", methods=["POST"])
def submit_customer():
    fullname = request.form.get("fullname", "").strip()
    phone = request.form.get("phone", "").strip()
    email = request.form.get("email", "").strip()
    customer_type = request.form.get("customer_type", "").strip()
    note = request.form.get("note", "").strip()

    if not fullname or not phone or not email or not customer_type:
        flash("กรุณากรอกข้อมูลให้ครบ", "error")
        return redirect(url_for("index") + "#contact-form")

    if customer_type not in {"สนใจสินค้า", "สอบถามบริการ"}:
        flash("ประเภทลูกค้าไม่ถูกต้อง", "error")
        return redirect(url_for("index") + "#contact-form")

    if not valid_phone(phone):
        flash("เบอร์โทรศัพท์ไม่ถูกต้อง", "error")
        return redirect(url_for("index") + "#contact-form")

    if not valid_email(email):
        flash("อีเมลไม่ถูกต้อง", "error")
        return redirect(url_for("index") + "#contact-form")

    db = get_db()
    db.execute(
        """
        INSERT INTO customers (fullname, phone, email, customer_type, note, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (fullname, phone, email, customer_type, note, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
    )
    db.commit()
    flash("บันทึกข้อมูลลูกค้าเรียบร้อยแล้ว", "success")
    return redirect(url_for("index") + "#contact-form")


@app.route("/admin")
def admin_index():
    if session.get("admin_logged_in"):
        return redirect(url_for("dashboard"))
    return redirect(url_for("admin_login"))


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    next_page = request.values.get("next", "")

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        next_page = request.form.get("next", "")

        if username == ADMIN_USER and password == ADMIN_PASS:
            session.permanent = True
            session["admin_logged_in"] = True
            flash("เข้าสู่ระบบสำเร็จ", "success")
            if is_safe_redirect_url(next_page):
                return redirect(next_page)
            return redirect(url_for("dashboard"))

        flash("ชื่อผู้ใช้หรือรหัสผ่านไม่ถูกต้อง", "error")

    return render_template("login.html", next_page=next_page)


@app.route("/admin/logout")
@login_required
def admin_logout():
    session.clear()
    flash("ออกจากระบบแล้ว", "success")
    return redirect(url_for("index"))


@app.route("/admin/dashboard")
@login_required
def dashboard():
    query = request.args.get("q", "").strip()
    db = get_db()
    if query:
        rows = db.execute(
            """
            SELECT * FROM customers
            WHERE fullname LIKE ? OR phone LIKE ? OR email LIKE ? OR customer_type LIKE ? OR note LIKE ?
            ORDER BY id DESC
            """,
            tuple([f"%{query}%"] * 5),
        ).fetchall()
    else:
        rows = db.execute("SELECT * FROM customers ORDER BY id DESC").fetchall()

    stats = db.execute("SELECT COUNT(*) AS total FROM customers").fetchone()
    return render_template("dashboard.html", customers=rows, query=query, total=stats["total"])


@app.route("/admin/delete/<int:customer_id>", methods=["POST"])
@login_required
def delete_customer(customer_id):
    db = get_db()
    db.execute("DELETE FROM customers WHERE id = ?", (customer_id,))
    db.commit()
    flash("ลบข้อมูลเรียบร้อยแล้ว", "success")
    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True, port="80808", host="0.0.0.0")