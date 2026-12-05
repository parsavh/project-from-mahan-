"""نقطهٔ شروع برنامه؛ بدون ساخت یا تغییر ساختار پایگاه داده."""

import os
import tkinter as tk
from tkinter import messagebox

from auth_window import LuxuryAuthApp
from database import DB_PATH, validate_database


def main():
    # هرگز SQLite را در حالت عادی برای فایل ناموجود باز نکن؛ sqlite3 در این حالت
    # ممکن است یک فایل خالی بسازد و کاربر تصور کند اطلاعات قبلی حذف شده‌اند.
    if not os.path.isfile(DB_PATH):
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            "پایگاه داده پیدا نشد",
            f"فایل دادهٔ موجود پیدا نشد:\n{DB_PATH}\n\n"
            "فایل store.db را از نسخهٔ اصلی پروژه در کنار main.py قرار بده.",
            parent=root,
        )
        root.destroy()
        return

    try:
        validate_database()
    except (RuntimeError, OSError) as exc:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("خطا در پایگاه داده", str(exc), parent=root)
        root.destroy()
        return

    root = tk.Tk()
    LuxuryAuthApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
