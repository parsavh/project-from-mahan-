"""مدیریت پنجره و جابه‌جایی بین صفحه‌های ورود، ثبت‌نام و بازیابی رمز."""

import ctypes
import os
import tkinter as tk

from screens import forgot_password, login, register
from ui_assets import draw_vertical_gradient


APP_DIR = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(APP_DIR, "fonts")


def _enable_windows_dpi():
    """تنظیم وضوح نمایش و بارگذاری قلم‌های همراه برنامه در ویندوز."""
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError):
        pass

    try:
        for filename in ("Vazirmatn.ttf", "Estedad.ttf"):
            path = os.path.join(FONT_DIR, filename)
            if os.path.exists(path):
                ctypes.windll.gdi32.AddFontResourceW(path)
    except (AttributeError, OSError):
        pass


_enable_windows_dpi()


class LuxuryAuthApp:
    """پنجره را می‌سازد و صفحهٔ فعال را مدیریت می‌کند."""

    SELLER_ROLES = frozenset({"admin", "seller"})

    COLORS = {
        "page": "#f4f1f3",
        "paper": "#ffffff",
        "ink": "#302532",
        "muted": "#827681",
        "line": "#e9e2e8",
        "field": "#fcfafb",
        "plum": "#56334f",
        "plum_dark": "#33243a",
        "plum_mid": "#704766",
        "rose": "#e7b8d1",
        "gold": "#dfc28f",
        "success": "#25754f",
        "success_bg": "#eff8f2",
        "danger": "#a43d55",
        "danger_bg": "#fff2f4",
        "focus": "#a45e86",
    }

    def __init__(self, root):
        self.root = root
        self.root.title("دیجی‌استایل | ورود به حساب")
        self.root.geometry("1160x790")
        self.root.minsize(980, 700)
        self.root.configure(bg=self.COLORS["page"])
        self.root.option_add("*Font", ("Vazirmatn", 10))

        self.current_user = None
        self.current_view = "login"
        self._build_shell()
        self.show_view("login")
        self.root.bind("<Escape>", self._escape_to_login)

    @classmethod
    def has_seller_access(cls, user):
        """فقط مدیر و فروشنده مجاز به دسترسی به بخش فروشنده هستند."""
        if not user:
            return False
        role = str(user.get("role", "")).strip().lower()
        return role in cls.SELLER_ROLES

    def _build_shell(self):
        stage = tk.Frame(self.root, bg=self.COLORS["page"])
        self.stage = stage
        stage.pack(fill="both", expand=True, padx=30, pady=28)

        self.card = tk.Frame(
            stage,
            bg=self.COLORS["paper"],
            highlightbackground="#e7dfe6",
            highlightthickness=1,
        )
        self.card.pack(fill="both", expand=True)
        self.card.grid_rowconfigure(0, weight=1)
        self.card.grid_columnconfigure(0, weight=1)
        self.card.grid_columnconfigure(1, minsize=370, weight=0)

        self.form_container = tk.Frame(self.card, bg=self.COLORS["paper"])
        self.form_container.grid(row=0, column=0, sticky="nsew")

        self.story_canvas = tk.Canvas(
            self.card, width=370, bg=self.COLORS["plum_dark"],
            highlightthickness=0, bd=0,
        )
        self.story_canvas.grid(row=0, column=1, sticky="nsew")
        self.story_canvas.bind("<Configure>", self._draw_story)

    def _draw_story(self, event=None):
        canvas = self.story_canvas
        width = max(1, canvas.winfo_width())
        height = max(1, canvas.winfo_height())
        if width < 100 or height < 100:
            return
        canvas.delete("all")
        draw_vertical_gradient(canvas, width, height, "#684363", "#30243a", steps=100)

        canvas.create_oval(width - 260, 78, width + 95, 433, outline="#86607c")
        canvas.create_oval(width - 218, 120, width + 55, 393, outline="#754e70")
        canvas.create_oval(width - 173, 165, width + 10, 348, outline="#8c6682")
        canvas.create_oval(
            width - 138, 200, width - 25, 313,
            fill="#563a57", outline="#ad7f9d",
        )
        canvas.create_text(
            width - 82, 257, text="✦", fill=self.COLORS["gold"],
            font=("Segoe UI Symbol", 35),
        )
        canvas.create_oval(38, 145, 46, 153, fill="#edc5dc", outline="")
        canvas.create_oval(width - 67, 108, width - 61, 114, fill="#dfc28f", outline="")
        canvas.create_text(
            width - 38, 42, text="دیجی‌استایل", anchor="e",
            fill="#ffffff", font=("Vazirmatn", 17, "bold"),
        )
        canvas.create_text(
            width - 180, 42, text="✦", fill=self.COLORS["gold"],
            font=("Segoe UI Symbol", 14, "bold"),
        )

        right = width - 38
        canvas.create_text(
            right, height * 0.59, text="انتخابی برای", anchor="e",
            fill="#e4cddd", font=("Vazirmatn", 12, "bold"),
        )
        canvas.create_text(
            right, height * 0.59 + 39, text="لحظه‌های ماندگار", anchor="e",
            fill="#ffffff", font=("Vazirmatn", 23, "bold"),
        )
        canvas.create_text(
            right, height * 0.59 + 77, text="از اینجا آغاز می‌شود", anchor="e",
            fill="#ffffff", font=("Vazirmatn", 17),
        )
        canvas.create_text(
            right, height * 0.59 + 131,
            text="کالای دلخواهت را پیدا کن؛\nبا خیال راحت و تجربه‌ای ساده.",
            anchor="ne", justify="right", fill="#d8c8d5",
            font=("Vazirmatn", 10), spacing=7,
        )
        canvas.create_line(38, height - 72, width - 38, height - 72, fill="#765973")
        canvas.create_text(
            right, height - 46, text="خریدی امن  ·  انتخابی مطمئن",
            anchor="e", fill="#eadde8", font=("Vazirmatn", 9),
        )

    def _escape_to_login(self, event=None):
        if self.current_view == "seller_dashboard":
            self.logout()
        elif self.current_view != "login":
            self.show_view("login")

    def _clear_form(self):
        for widget in self.form_container.winfo_children():
            widget.destroy()

    def show_view(self, view_name):
        builders = {
            "login": login.build,
            "forgot": forgot_password.build,
            "register": register.build,
        }
        builder = builders.get(view_name)
        if builder is None:
            raise ValueError(f"صفحهٔ ناشناخته: {view_name}")
        self.current_view = view_name
        self._clear_form()
        builder(self)

    def on_login_success(self, user):
        """ورود به بخش فروشنده را به نقش مدیر یا فروشنده محدود می‌کند."""
        from tkinter import messagebox

        if not self.has_seller_access(user):
            self.current_user = None
            messagebox.showerror(
                "عدم دسترسی",
                "حساب شما مجوز ورود به پنل فروشنده را ندارد.\n"
                "فقط مدیر و فروشنده می‌توانند وارد این بخش شوند.",
                parent=self.root,
            )
            self.show_view("login")
            return False

        self.current_user = user
        self.stage.pack_forget()
        from screens import seller_dashboard
        seller_dashboard.build(self, user)
        self.current_view = "seller_dashboard"
        return True

    def logout(self):
        """خروج از پنل و بازگشت به فرم ورود."""
        self.current_user = None
        dashboard = getattr(self, "dashboard_view", None)
        if dashboard is not None:
            dashboard.destroy()
            self.dashboard_view = None
        self.stage.pack(fill="both", expand=True, padx=30, pady=28)
        self.show_view("login")
