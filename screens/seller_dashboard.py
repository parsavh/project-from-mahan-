"""پنل اولیهٔ مدیر و فروشنده؛ بدون وابستگی به تغییرات پایگاه داده."""
import tkinter as tk

BG = "#f4f1f3"
PAPER = "#ffffff"
PLUM = "#33243a"
PLUM_LIGHT = "#56334f"
GOLD = "#dfc28f"
INK = "#302532"
MUTED = "#827681"


def build(app, user):
    """نمایش پنل پس از تأیید نقش کاربر."""
    page = tk.Frame(app.root, bg=BG)
    page.pack(fill="both", expand=True)

    sidebar = tk.Frame(page, bg=PLUM, width=245)
    sidebar.pack(side="right", fill="y")
    sidebar.pack_propagate(False)

    tk.Label(sidebar, text="دیجی‌استایل", bg=PLUM, fg="white",
             font=("Vazirmatn", 21, "bold"), anchor="e").pack(
                 fill="x", padx=24, pady=(32, 4))
    tk.Label(sidebar, text="پنل مدیریت فروشگاه", bg=PLUM, fg="#d8c8d5",
             font=("Vazirmatn", 10), anchor="e").pack(
                 fill="x", padx=24, pady=(0, 35))
    tk.Label(sidebar, text="⌂   داشبورد", bg=PLUM_LIGHT, fg="white",
             font=("Vazirmatn", 12, "bold"), anchor="e",
             padx=18, pady=13).pack(fill="x", padx=12)

    role = "مدیر سیستم" if user.get("role", "").strip().lower() == "admin" else "فروشنده"
    tk.Label(sidebar, text=f"نقش: {role}", bg=PLUM, fg=GOLD,
             font=("Vazirmatn", 10), anchor="e").pack(
                 side="bottom", fill="x", padx=24, pady=(0, 18))
    tk.Button(sidebar, text="خروج از حساب", command=app.logout,
              bg="#704766", fg="white", activebackground="#8b587c",
              activeforeground="white", relief="flat", bd=0,
              font=("Vazirmatn", 10, "bold"), cursor="hand2",
              padx=12, pady=10).pack(side="bottom", fill="x", padx=16, pady=12)

    content = tk.Frame(page, bg=BG)
    content.pack(side="left", fill="both", expand=True, padx=34, pady=30)
    tk.Label(content, text="داشبورد", bg=BG, fg=INK,
             font=("Vazirmatn", 24, "bold"), anchor="e").pack(
                 fill="x", pady=(8, 4))
    name = user.get("full_name") or user.get("username") or "کاربر"
    tk.Label(content, text=f"خوش آمدی، {name}", bg=BG, fg=MUTED,
             font=("Vazirmatn", 12), anchor="e").pack(
                 fill="x", pady=(0, 24))

    welcome = tk.Frame(content, bg=PAPER, highlightbackground="#e9e2e8",
                       highlightthickness=1)
    welcome.pack(fill="x", ipady=22)
    tk.Label(welcome, text="ورود به پنل با موفقیت انجام شد",
             bg=PAPER, fg=PLUM_LIGHT, font=("Vazirmatn", 16, "bold"),
             anchor="e").pack(fill="x", padx=26, pady=(18, 8))
    tk.Label(welcome,
             text="حساب شما مجوز دسترسی به پنل فروشنده را دارد.\n"
                  "برای اتصال مدیریت کالا، دسته‌بندی و موجودی، ابتدا باید "
                  "ساختار واقعی جداول موجود در store.db بررسی شود.",
             bg=PAPER, fg=MUTED, font=("Vazirmatn", 10),
             justify="right", anchor="e").pack(fill="x", padx=26, pady=(0, 18))
    app.dashboard_view = page
