"""لایهٔ دسترسی SQLite؛ این ماژول هرگز جدول نمی‌سازد یا دادهٔ نمونه درج نمی‌کند."""

import os
import sqlite3
import hashlib
import hmac
from contextlib import contextmanager

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "store.db")


def hash_password(password: str) -> str:
    """هش سازگار با نسخهٔ فعلی برای اعتبارسنجی حساب‌های موجود."""
    salt = "digi_luxury_salt_2026"
    return hashlib.sha256((password + salt).encode("utf-8")).hexdigest()


def get_db():
    """اتصال به فایل موجود؛ mode=rw مانع ساخت ناخواستهٔ فایل خالی می‌شود."""
    if not os.path.isfile(DB_PATH):
        raise FileNotFoundError(
            f"فایل پایگاه داده پیدا نشد: {DB_PATH}. "
            "فایل اصلی store.db را در پوشهٔ پروژه قرار بده."
        )
    uri = "file:" + DB_PATH.replace(os.sep, "/") + "?mode=rw"
    conn = sqlite3.connect(uri, uri=True, timeout=5.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout = 5000")
    return conn


@contextmanager
def _connection():
    """اتصال را حتی هنگام بروز خطا می‌بندد."""
    conn = get_db()
    try:
        yield conn
    finally:
        conn.close()


def validate_database():
    """فقط وجود فایل و جدول‌های موردنیاز ورود را بررسی می‌کند؛ تغییری نمی‌دهد."""
    with _connection() as conn:
        tables = {
            row["name"]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            ).fetchall()
        }
        if "users" not in tables:
            raise RuntimeError(
                "جدول users در store.db موجود نیست. "
                "ساختار دیتابیس تغییر داده نشده است؛ فایل صحیح را بررسی کن."
            )
        columns = {
            row["name"] for row in conn.execute("PRAGMA table_info(users)")
        }
        required = {
            "id", "username", "password_hash", "full_name",
            "role", "security_question", "security_answer",
        }
        missing = sorted(required - columns)
        if missing:
            raise RuntimeError(
                "ستون‌های لازم در جدول users پیدا نشدند: " + ", ".join(missing)
            )


def authenticate_user(username, password):
    """حساب را با query پارامتری بررسی می‌کند."""
    username = (username or "").strip()
    if not username or not password:
        return None
    with _connection() as conn:
        user = conn.execute(
            "SELECT * FROM users WHERE username = ? LIMIT 1", (username,)
        ).fetchone()
        if user and hmac.compare_digest(user["password_hash"], hash_password(password)):
            return dict(user)
    return None


def register_user(username, password, full_name, security_question, security_answer):
    """کاربر عادی را بدون تغییر ساختار جدول ثبت می‌کند."""
    username = (username or "").strip()
    full_name = (full_name or "").strip()
    security_question = (security_question or "").strip()
    security_answer = (security_answer or "").strip().lower()

    if not all((username, password, full_name, security_question, security_answer)):
        return False, "لطفاً تمامی فیلدهای لازم را تکمیل کنید."
    if len(password) < 8:
        return False, "رمز عبور باید حداقل ۸ نویسه داشته باشد."
    if len(username) > 64 or len(full_name) > 120:
        return False, "طول نام کاربری یا نام کامل بیش از حد مجاز است."

    try:
        with _connection() as conn:
            conn.execute(
                """
                INSERT INTO users
                    (username, password_hash, full_name, role, security_question, security_answer)
                VALUES (?, ?, ?, 'user', ?, ?)
                """,
                (
                    username, hash_password(password), full_name,
                    security_question, security_answer,
                ),
            )
            conn.commit()
        return True, "حساب کاربری شما با موفقیت ایجاد شد."
    except sqlite3.IntegrityError:
        return False, "این نام کاربری قبلاً در سیستم ثبت شده است."
    except (sqlite3.Error, OSError) as exc:
        return False, f"خطا در ثبت‌نام: {exc}"


def get_user_security_question(username):
    """پرسش امنیتی کاربر را برمی‌گرداند."""
    username = (username or "").strip()
    if not username:
        return None
    with _connection() as conn:
        row = conn.execute(
            "SELECT security_question FROM users WHERE username = ? LIMIT 1",
            (username,),
        ).fetchone()
        return row["security_question"] if row else None


def reset_user_password(username, security_answer, new_password):
    """رمز را پس از تطبیق پاسخ امنیتی تغییر می‌دهد."""
    username = (username or "").strip()
    security_answer = (security_answer or "").strip().lower()
    if not username or not security_answer or not new_password:
        return False, "همه فیلدها را کامل کن."
    if len(new_password) < 8:
        return False, "رمز عبور جدید باید حداقل ۸ نویسه داشته باشد."

    try:
        with _connection() as conn:
            row = conn.execute(
                "SELECT security_answer FROM users WHERE username = ? LIMIT 1",
                (username,),
            ).fetchone()
            if not row:
                return False, "اطلاعات بازیابی صحیح نیست."
            stored = (row["security_answer"] or "").strip().lower()
            if not hmac.compare_digest(stored, security_answer):
                return False, "اطلاعات بازیابی صحیح نیست."
            conn.execute(
                "UPDATE users SET password_hash = ? WHERE username = ?",
                (hash_password(new_password), username),
            )
            conn.commit()
        return True, "رمز عبور با موفقیت به‌روزرسانی شد. اکنون وارد شوید."
    except (sqlite3.Error, OSError) as exc:
        return False, f"خطا در بازیابی رمز: {exc}"
