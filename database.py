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


# توابع مدیریتی؛ فقط روی جدول‌های موجود کار می‌کنند و هیچ DDL اجرا نمی‌کنند.
def _table_columns(conn, table):
    """نام ستون‌های یک جدول موجود را به‌شکل امن می‌خواند."""
    allowed = {"users", "categories", "products", "orders", "order_items"}
    if table not in allowed:
        raise ValueError("نام جدول معتبر نیست.")
    exists = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",
        (table,),
    ).fetchone()
    if not exists:
        return set()
    return {row["name"] for row in conn.execute(f"PRAGMA table_info({table})")}


def _require_table(conn, table, required):
    columns = _table_columns(conn, table)
    if not columns:
        raise RuntimeError(f"جدول {table} در store.db وجود ندارد.")
    missing = set(required) - columns
    if missing:
        raise RuntimeError(
            f"ساختار جدول {table} با نسخه برنامه سازگار نیست؛ ستون‌های لازم: "
            + ", ".join(sorted(missing))
        )
    return columns


def get_dashboard_stats():
    """آمار پنل را از جدول‌های موجود می‌خواند."""
    with _connection() as conn:
        stats = {}
        for table, key in (
            ("products", "products"),
            ("categories", "categories"),
            ("orders", "orders"),
            ("users", "users"),
        ):
            if _table_columns(conn, table):
                stats[key] = conn.execute(
                    f"SELECT COUNT(*) AS n FROM {table}"
                ).fetchone()["n"]
            else:
                stats[key] = None
        if _table_columns(conn, "orders") and {"total_price"} <= _table_columns(conn, "orders"):
            stats["sales"] = conn.execute(
                "SELECT COALESCE(SUM(total_price), 0) AS n FROM orders"
            ).fetchone()["n"]
        else:
            stats["sales"] = None
        return stats


def list_categories():
    with _connection() as conn:
        _require_table(conn, "categories", {"id", "name", "description", "icon"})
        return [dict(row) for row in conn.execute(
            "SELECT id, name, description, icon FROM categories ORDER BY name"
        ).fetchall()]


def save_category(name, description="", icon="🛍️", category_id=None):
    name = (name or "").strip()
    if not name:
        return False, "نام دسته‌بندی را وارد کنید."
    try:
        with _connection() as conn:
            _require_table(conn, "categories", {"id", "name", "description", "icon"})
            if category_id is None:
                conn.execute(
                    "INSERT INTO categories(name, description, icon) VALUES (?, ?, ?)",
                    (name, description.strip(), icon),
                )
            else:
                conn.execute(
                    "UPDATE categories SET name=?, description=?, icon=? WHERE id=?",
                    (name, description.strip(), icon, int(category_id)),
                )
            conn.commit()
        return True, "دسته‌بندی ذخیره شد."
    except sqlite3.IntegrityError:
        return False, "این نام دسته‌بندی قبلاً ثبت شده است."
    except (sqlite3.Error, OSError, ValueError, RuntimeError) as exc:
        return False, str(exc)


def delete_category(category_id):
    try:
        with _connection() as conn:
            _require_table(conn, "categories", {"id", "name"})
            _require_table(conn, "products", {"category_id"})
            used = conn.execute(
                "SELECT 1 FROM products WHERE category_id=? LIMIT 1",
                (int(category_id),),
            ).fetchone()
            if used:
                return False, "این دسته‌بندی محصول دارد؛ ابتدا محصولات آن را منتقل یا حذف کنید."
            conn.execute("DELETE FROM categories WHERE id=?", (int(category_id),))
            conn.commit()
        return True, "دسته‌بندی حذف شد."
    except (sqlite3.Error, OSError, ValueError, RuntimeError) as exc:
        return False, str(exc)


def list_products(search=""):
    with _connection() as conn:
        _require_table(conn, "products", {
            "id", "category_id", "unique_code", "name", "price", "stock", "description"
        })
        _require_table(conn, "categories", {"id", "name"})
        return [dict(row) for row in conn.execute(
            """
            SELECT p.id, p.category_id, p.unique_code, p.name, p.price,
                   p.stock, p.description, c.name AS category_name
            FROM products AS p
            LEFT JOIN categories AS c ON c.id=p.category_id
            WHERE p.name LIKE ? OR p.unique_code LIKE ?
            ORDER BY p.id DESC
            """,
            (f"%{search.strip()}%", f"%{search.strip()}%"),
        ).fetchall()]


def save_product(category_id, unique_code, name, price, stock, description="", product_id=None):
    name = (name or "").strip()
    unique_code = (unique_code or "").strip()
    try:
        price, stock, category_id = int(price), int(stock), int(category_id)
        if not name or not unique_code:
            return False, "نام و کد محصول الزامی است."
        if price < 0 or stock < 0:
            return False, "قیمت و موجودی نمی‌توانند منفی باشند."
        with _connection() as conn:
            _require_table(conn, "products", {
                "id", "category_id", "unique_code", "name", "price", "stock", "description"
            })
            if not conn.execute("SELECT 1 FROM categories WHERE id=?", (category_id,)).fetchone():
                return False, "دسته‌بندی انتخاب‌شده وجود ندارد."
            if product_id is None:
                conn.execute(
                    """INSERT INTO products
                       (category_id, unique_code, name, price, stock, description)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (category_id, unique_code, name, price, stock, description.strip()),
                )
            else:
                conn.execute(
                    """UPDATE products SET category_id=?, unique_code=?, name=?,
                       price=?, stock=?, description=? WHERE id=?""",
                    (category_id, unique_code, name, price, stock, description.strip(), int(product_id)),
                )
            conn.commit()
        return True, "محصول ذخیره شد."
    except sqlite3.IntegrityError:
        return False, "کد محصول تکراری است."
    except (sqlite3.Error, OSError, ValueError, RuntimeError) as exc:
        return False, str(exc)


def delete_product(product_id):
    try:
        with _connection() as conn:
            _require_table(conn, "products", {"id"})
            conn.execute("DELETE FROM products WHERE id=?", (int(product_id),))
            conn.commit()
        return True, "محصول حذف شد."
    except (sqlite3.Error, OSError, ValueError, RuntimeError) as exc:
        return False, str(exc)


def list_orders():
    with _connection() as conn:
        _require_table(conn, "orders", {
            "id", "user_id", "order_code", "total_price", "status", "created_at"
        })
        _require_table(conn, "users", {"id", "username", "full_name"})
        return [dict(row) for row in conn.execute(
            """SELECT o.id, o.order_code, o.total_price, o.status, o.created_at,
                      u.username, u.full_name
               FROM orders o LEFT JOIN users u ON u.id=o.user_id
               ORDER BY o.id DESC LIMIT 500"""
        ).fetchall()]


def update_order_status(order_id, status):
    allowed = {"ثبت شده", "در حال پردازش", "ارسال شده", "تکمیل شده", "لغو شده"}
    if status not in allowed:
        return False, "وضعیت سفارش معتبر نیست."
    try:
        with _connection() as conn:
            _require_table(conn, "orders", {"id", "status"})
            conn.execute("UPDATE orders SET status=? WHERE id=?", (status, int(order_id)))
            conn.commit()
        return True, "وضعیت سفارش به‌روزرسانی شد."
    except (sqlite3.Error, OSError, ValueError, RuntimeError) as exc:
        return False, str(exc)
