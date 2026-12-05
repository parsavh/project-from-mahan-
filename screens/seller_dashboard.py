"""پنل مدیریتی فروشگاه بر پایه جدول‌های موجود در store.db."""
import tkinter as tk
from tkinter import ttk, messagebox

import database


BG = "#f4f1f3"
PAPER = "#ffffff"
PLUM = "#33243a"
PLUM_MID = "#56334f"
GOLD = "#dfc28f"
INK = "#302532"
MUTED = "#827681"
LINE = "#e9e2e8"


class SellerDashboard:
    def __init__(self, app, user):
        self.app = app
        self.user = user
        self.root = app.root
        self.role = str(user.get("role", "")).lower()
        self.page = tk.Frame(self.root, bg=BG)
        self.page.pack(fill="both", expand=True)
        self._style()
        self._build_shell()
        self.show_dashboard()

    def _style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure(
            "Treeview", rowheight=34, font=("Vazirmatn", 10),
            background=PAPER, fieldbackground=PAPER, foreground=INK,
        )
        style.configure(
            "Treeview.Heading", font=("Vazirmatn", 10, "bold"),
            background="#eee7ed", foreground=PLUM,
        )
        style.map("Treeview", background=[("selected", "#eadce7")],
                  foreground=[("selected", INK)])

    def _build_shell(self):
        self.sidebar = tk.Frame(self.page, bg=PLUM, width=235)
        self.sidebar.pack(side="right", fill="y")
        self.sidebar.pack_propagate(False)

        tk.Label(self.sidebar, text="دیجی‌استایل", bg=PLUM, fg="white",
                 font=("Vazirmatn", 21, "bold"), anchor="e").pack(
                     fill="x", padx=22, pady=(28, 2))
        tk.Label(self.sidebar, text="سامانه مدیریت فروشگاه", bg=PLUM,
                 fg="#d8c8d5", font=("Vazirmatn", 9), anchor="e").pack(
                     fill="x", padx=22, pady=(0, 28))

        self.nav_buttons = {}
        items = [
            ("dashboard", "⌂   داشبورد", self.show_dashboard),
            ("products", "▣   مدیریت محصولات", self.show_products),
            ("categories", "▤   دسته‌بندی‌ها", self.show_categories),
            ("orders", "▧   سفارش‌ها", self.show_orders),
            ("stores", "▦   فروشگاه‌ها", self.show_stores),
        ]
        for key, label, command in items:
            button = tk.Button(
                self.sidebar, text=label, command=command, anchor="e",
                bg=PLUM, fg="#f4edf3", activebackground=PLUM_MID,
                activeforeground="white", relief="flat", bd=0,
                font=("Vazirmatn", 10, "bold"), padx=18, pady=13,
                cursor="hand2",
            )
            button.pack(fill="x", padx=10, pady=2)
            self.nav_buttons[key] = button

        bottom = tk.Frame(self.sidebar, bg=PLUM)
        bottom.pack(side="bottom", fill="x", padx=16, pady=16)
        display_name = self.user.get("full_name") or self.user.get("username", "")
        role_title = "مدیر سیستم" if self.role == "admin" else "فروشنده"
        tk.Label(bottom, text=display_name, bg=PLUM, fg="white",
                 font=("Vazirmatn", 10, "bold"), anchor="e").pack(fill="x")
        tk.Label(bottom, text=role_title, bg=PLUM, fg=GOLD,
                 font=("Vazirmatn", 9), anchor="e").pack(fill="x", pady=(0, 12))
        tk.Button(bottom, text="خروج از حساب", command=self.app.logout,
                  bg="#704766", fg="white", activebackground="#8b587c",
                  activeforeground="white", relief="flat", bd=0,
                  font=("Vazirmatn", 10, "bold"), cursor="hand2",
                  pady=9).pack(fill="x")

        self.main = tk.Frame(self.page, bg=BG)
        self.main.pack(side="left", fill="both", expand=True, padx=28, pady=24)

    def _activate(self, key):
        for name, button in self.nav_buttons.items():
            button.configure(bg=PLUM_MID if name == key else PLUM)

    def _clear(self):
        for widget in self.main.winfo_children():
            widget.destroy()

    def _header(self, title, subtitle=""):
        top = tk.Frame(self.main, bg=BG)
        top.pack(fill="x", pady=(0, 18))
        tk.Label(top, text=title, bg=BG, fg=INK,
                 font=("Vazirmatn", 22, "bold"), anchor="e").pack(fill="x")
        if subtitle:
            tk.Label(top, text=subtitle, bg=BG, fg=MUTED,
                     font=("Vazirmatn", 10), anchor="e").pack(fill="x", pady=(2, 0))

    def _card(self, parent, title, value, note=""):
        card = tk.Frame(parent, bg=PAPER, highlightbackground=LINE, highlightthickness=1)
        tk.Label(card, text=title, bg=PAPER, fg=MUTED,
                 font=("Vazirmatn", 9), anchor="e").pack(fill="x", padx=15, pady=(13, 3))
        tk.Label(card, text=value, bg=PAPER, fg=PLUM,
                 font=("Vazirmatn", 20, "bold"), anchor="e").pack(fill="x", padx=15)
        if note:
            tk.Label(card, text=note, bg=PAPER, fg=MUTED,
                     font=("Vazirmatn", 8), anchor="e").pack(fill="x", padx=15, pady=(1, 12))
        return card

    def _error(self, exc):
        messagebox.showerror("خطا در خواندن اطلاعات", str(exc), parent=self.root)

    def show_dashboard(self):
        self._activate("dashboard")
        self._clear()
        self._header("داشبورد مدیریت", "نمای کلی اطلاعات ثبت‌شده در پایگاه داده")
        try:
            stats = database.get_dashboard_stats()
        except Exception as exc:
            self._error(exc)
            return
        cards = tk.Frame(self.main, bg=BG)
        cards.pack(fill="x")
        values = [
            ("تعداد محصولات", stats["products"]),
            ("دسته‌بندی‌ها", stats["categories"]),
            ("سفارش‌ها", stats["orders"]),
            ("کاربران", stats["users"]),
        ]
        for title, value in values:
            card = self._card(cards, title, "—" if value is None else f"{value:,}")
            card.pack(side="right", fill="x", expand=True, padx=(0, 10), pady=(0, 12))
        sales = "—" if stats["sales"] is None else f'{stats["sales"]:,} تومان'
        sales_card = self._card(self.main, "مجموع مبلغ سفارش‌ها", sales,
                                "جمع total_price سفارش‌های ثبت‌شده")
        sales_card.pack(fill="x", pady=(0, 14))

        panel = tk.Frame(self.main, bg=PAPER, highlightbackground=LINE, highlightthickness=1)
        panel.pack(fill="both", expand=True)
        tk.Label(panel, text="دسترسی سریع", bg=PAPER, fg=INK,
                 font=("Vazirmatn", 13, "bold"), anchor="e").pack(
                     fill="x", padx=18, pady=(16, 10))
        actions = tk.Frame(panel, bg=PAPER)
        actions.pack(fill="x", padx=16, pady=(0, 18))
        for label, command in (
            ("افزودن محصول", lambda: self.product_dialog()),
            ("افزودن دسته‌بندی", lambda: self.category_dialog()),
            ("مشاهده سفارش‌ها", self.show_orders),
        ):
            tk.Button(actions, text=label, command=command, bg="#f5edf3",
                      fg=PLUM, activebackground="#eadce7", relief="flat",
                      font=("Vazirmatn", 10, "bold"), padx=16, pady=10,
                      cursor="hand2").pack(side="right", padx=(0, 8))
        tk.Label(panel, text="توجه: مدیریت سه فروشگاه هنوز به‌صورت مستقل قابل ذخیره نیست؛ "
                 "ساختار فعلی products ستون شناسه فروشگاه ندارد و جدول stores نیز در طرح اصلی دیتابیس تعریف نشده است.",
                 bg=PAPER, fg="#8a5a35", font=("Vazirmatn", 9),
                 anchor="e", justify="right", wraplength=850).pack(
                     fill="x", padx=18, pady=(4, 18))

    def _tree(self, parent, columns, headings, widths=None):
        holder = tk.Frame(parent, bg=PAPER)
        holder.pack(fill="both", expand=True)
        tree = ttk.Treeview(holder, columns=columns, show="headings")
        for i, (col, heading) in enumerate(zip(columns, headings)):
            tree.heading(col, text=heading, anchor="e")
            tree.column(col, width=(widths[i] if widths else 130),
                        anchor="e", stretch=True)
        ybar = ttk.Scrollbar(holder, orient="vertical", command=tree.yview)
        xbar = ttk.Scrollbar(holder, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=ybar.set, xscrollcommand=xbar.set)
        tree.pack(side="top", fill="both", expand=True)
        ybar.pack(side="right", fill="y")
        xbar.pack(side="bottom", fill="x")
        return tree

    def _toolbar(self, parent, buttons):
        bar = tk.Frame(parent, bg=BG)
        bar.pack(fill="x", pady=(0, 12))
        for label, command in buttons:
            tk.Button(bar, text=label, command=command, bg=PLUM,
                      fg="white", activebackground=PLUM_MID,
                      activeforeground="white", relief="flat", bd=0,
                      font=("Vazirmatn", 9, "bold"), padx=13, pady=8,
                      cursor="hand2").pack(side="right", padx=(0, 7))
        return bar

    def show_products(self):
        self._activate("products")
        self._clear()
        self._header("مدیریت محصولات", "افزودن، ویرایش، جست‌وجو و حذف محصولات")
        bar = self._toolbar(self.main, [
            ("افزودن محصول +", self.product_dialog),
            ("ویرایش انتخاب‌شده", self.edit_selected_product),
            ("حذف انتخاب‌شده", self.delete_selected_product),
            ("به‌روزرسانی", self.show_products),
        ])
        self.search_var = tk.StringVar()
        search = tk.Entry(bar, textvariable=self.search_var, justify="right",
                          font=("Vazirmatn", 10), relief="solid", bd=1, width=25)
        search.pack(side="left", padx=5)
        search.insert(0, "جست‌وجوی نام یا کد")
        search.bind("<Return>", lambda _e: self._load_products())
        self.product_tree = self._tree(
            self.main, ("id", "code", "name", "category", "price", "stock"),
            ("شناسه", "کد محصول", "نام محصول", "دسته‌بندی", "قیمت (تومان)", "موجودی"),
            (55, 120, 180, 130, 130, 85),
        )
        self._load_products()

    def _load_products(self):
        try:
            term = self.search_var.get().strip()
            if term == "جست‌وجوی نام یا کد":
                term = ""
            rows = database.list_products(term)
            self.product_tree.delete(*self.product_tree.get_children())
            for row in rows:
                self.product_tree.insert("", "end", iid=str(row["id"]), values=(
                    row["id"], row["unique_code"], row["name"],
                    row["category_name"] or "—", f'{row["price"]:,}',
                    f'{row["stock"]:,}',
                ))
        except Exception as exc:
            self._error(exc)

    def _selected_id(self, tree):
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("انتخاب لازم است", "ابتدا یک ردیف را انتخاب کنید.", parent=self.root)
            return None
        return int(selected[0])

    def product_dialog(self, product=None):
        try:
            categories = database.list_categories()
        except Exception as exc:
            self._error(exc)
            return
        if not categories:
            messagebox.showwarning("دسته‌بندی لازم است",
                                   "ابتدا از بخش دسته‌بندی‌ها یک دسته ایجاد کنید.",
                                   parent=self.root)
            return
        win = tk.Toplevel(self.root)
        win.title("ویرایش محصول" if product else "افزودن محصول")
        win.configure(bg=BG)
        win.transient(self.root)
        win.grab_set()
        win.geometry("510x540")
        body = tk.Frame(win, bg=PAPER, padx=22, pady=18)
        body.pack(fill="both", expand=True, padx=14, pady=14)
        tk.Label(body, text="اطلاعات محصول", bg=PAPER, fg=PLUM,
                 font=("Vazirmatn", 16, "bold"), anchor="e").pack(fill="x", pady=(0, 14))
        fields = {}
        def add_entry(key, label, value=""):
            tk.Label(body, text=label, bg=PAPER, fg=INK,
                     font=("Vazirmatn", 9, "bold"), anchor="e").pack(fill="x", pady=(5, 2))
            entry = tk.Entry(body, justify="right", font=("Vazirmatn", 10))
            entry.pack(fill="x", ipady=6)
            entry.insert(0, str(value if value is not None else ""))
            fields[key] = entry
        tk.Label(body, text="دسته‌بندی", bg=PAPER, fg=INK,
                 font=("Vazirmatn", 9, "bold"), anchor="e").pack(fill="x", pady=(5, 2))
        cat_var = tk.StringVar()
        cat_box = ttk.Combobox(body, textvariable=cat_var, state="readonly",
                               justify="right", font=("Vazirmatn", 10),
                               values=[f'{c["id"]} - {c["name"]}' for c in categories])
        cat_box.pack(fill="x", ipady=4)
        add_entry("code", "کد محصول", product["unique_code"] if product else "")
        add_entry("name", "نام محصول", product["name"] if product else "")
        add_entry("price", "قیمت به تومان", product["price"] if product else "")
        add_entry("stock", "موجودی", product["stock"] if product else "0")
        add_entry("description", "توضیحات", product["description"] if product else "")
        current_cat = product["category_id"] if product else categories[0]["id"]
        for c in categories:
            if c["id"] == current_cat:
                cat_var.set(f'{c["id"]} - {c["name"]}')
                break
        def save():
            try:
                cat_id = int(cat_var.get().split(" - ", 1)[0])
            except (ValueError, IndexError):
                messagebox.showerror("خطا", "دسته‌بندی را انتخاب کنید.", parent=win)
                return
            ok, msg = database.save_product(
                cat_id, fields["code"].get(), fields["name"].get(),
                fields["price"].get(), fields["stock"].get(),
                fields["description"].get(), product["id"] if product else None,
            )
            if ok:
                win.destroy()
                self._load_products()
            else:
                messagebox.showerror("ذخیره نشد", msg, parent=win)
        tk.Button(body, text="ذخیره محصول", command=save, bg=PLUM, fg="white",
                  activebackground=PLUM_MID, relief="flat",
                  font=("Vazirmatn", 10, "bold"), pady=9).pack(fill="x", pady=(18, 0))

    def edit_selected_product(self):
        product_id = self._selected_id(self.product_tree)
        if product_id is None:
            return
        try:
            product = next((p for p in database.list_products()
                            if p["id"] == product_id), None)
            if product:
                self.product_dialog(product)
        except Exception as exc:
            self._error(exc)

    def delete_selected_product(self):
        product_id = self._selected_id(self.product_tree)
        if product_id is None:
            return
        if messagebox.askyesno("حذف محصول", "از حذف این محصول مطمئن هستید؟", parent=self.root):
            ok, msg = database.delete_product(product_id)
            if ok:
                self._load_products()
            else:
                messagebox.showerror("خطا", msg, parent=self.root)

    def show_categories(self):
        self._activate("categories")
        self._clear()
        self._header("دسته‌بندی محصولات", "مدیریت دسته‌های ثبت‌شده در دیتابیس")
        self._toolbar(self.main, [
            ("افزودن دسته +", lambda: self.category_dialog()),
            ("ویرایش انتخاب‌شده", self.edit_selected_category),
            ("حذف انتخاب‌شده", self.delete_selected_category),
            ("به‌روزرسانی", self.show_categories),
        ])
        self.category_tree = self._tree(
            self.main, ("id", "name", "description", "icon"),
            ("شناسه", "نام دسته", "توضیحات", "آیکون"), (65, 180, 350, 90)
        )
        self._load_categories()

    def _load_categories(self):
        try:
            rows = database.list_categories()
            self.category_tree.delete(*self.category_tree.get_children())
            for row in rows:
                self.category_tree.insert("", "end", iid=str(row["id"]),
                    values=(row["id"], row["name"], row["description"] or "", row["icon"] or ""))
        except Exception as exc:
            self._error(exc)

    def category_dialog(self, category=None):
        win = tk.Toplevel(self.root)
        win.title("ویرایش دسته‌بندی" if category else "افزودن دسته‌بندی")
        win.configure(bg=PAPER)
        win.transient(self.root)
        win.grab_set()
        win.geometry("430x310")
        body = tk.Frame(win, bg=PAPER, padx=22, pady=18)
        body.pack(fill="both", expand=True)
        inputs = {}
        for key, label, value in (
            ("name", "نام دسته‌بندی", category["name"] if category else ""),
            ("description", "توضیحات", category["description"] if category else ""),
            ("icon", "آیکون", category["icon"] if category else "🛍️"),
        ):
            tk.Label(body, text=label, bg=PAPER, fg=INK,
                     font=("Vazirmatn", 9, "bold"), anchor="e").pack(fill="x", pady=(7, 2))
            entry = tk.Entry(body, justify="right", font=("Vazirmatn", 10))
            entry.pack(fill="x", ipady=5)
            entry.insert(0, value or "")
            inputs[key] = entry
        def save():
            ok, msg = database.save_category(
                inputs["name"].get(), inputs["description"].get(),
                inputs["icon"].get(), category["id"] if category else None,
            )
            if ok:
                win.destroy()
                self._load_categories()
            else:
                messagebox.showerror("ذخیره نشد", msg, parent=win)
        tk.Button(body, text="ذخیره", command=save, bg=PLUM, fg="white",
                  relief="flat", font=("Vazirmatn", 10, "bold"), pady=8).pack(fill="x", pady=15)

    def edit_selected_category(self):
        category_id = self._selected_id(self.category_tree)
        if category_id is None:
            return
        try:
            category = next((c for c in database.list_categories()
                             if c["id"] == category_id), None)
            if category:
                self.category_dialog(category)
        except Exception as exc:
            self._error(exc)

    def delete_selected_category(self):
        category_id = self._selected_id(self.category_tree)
        if category_id is None:
            return
        if messagebox.askyesno("حذف دسته‌بندی", "این دسته‌بندی حذف شود؟", parent=self.root):
            ok, msg = database.delete_category(category_id)
            if ok:
                self._load_categories()
            else:
                messagebox.showwarning("امکان حذف نیست", msg, parent=self.root)

    def show_orders(self):
        self._activate("orders")
        self._clear()
        self._header("مدیریت سفارش‌ها", "آخرین ۵۰۰ سفارش ثبت‌شده")
        self._toolbar(self.main, [
            ("تغییر وضعیت سفارش", self.change_order_status),
            ("به‌روزرسانی", self.show_orders),
        ])
        self.order_tree = self._tree(
            self.main, ("id", "code", "customer", "total", "status", "created"),
            ("شناسه", "کد سفارش", "مشتری", "مبلغ (تومان)", "وضعیت", "تاریخ ثبت"),
            (55, 130, 150, 130, 120, 160)
        )
        self._load_orders()

    def _load_orders(self):
        try:
            rows = database.list_orders()
            self.order_tree.delete(*self.order_tree.get_children())
            for row in rows:
                self.order_tree.insert("", "end", iid=str(row["id"]), values=(
                    row["id"], row["order_code"], row["full_name"] or row["username"] or "—",
                    f'{row["total_price"]:,}', row["status"], row["created_at"],
                ))
        except Exception as exc:
            self._error(exc)

    def change_order_status(self):
        order_id = self._selected_id(self.order_tree)
        if order_id is None:
            return
        statuses = ("ثبت شده", "در حال پردازش", "ارسال شده", "تکمیل شده", "لغو شده")
        win = tk.Toplevel(self.root)
        win.title("تغییر وضعیت سفارش")
        win.configure(bg=PAPER)
        win.transient(self.root)
        win.grab_set()
        tk.Label(win, text="وضعیت جدید سفارش", bg=PAPER, fg=INK,
                 font=("Vazirmatn", 10, "bold")).pack(padx=20, pady=(18, 8))
        var = tk.StringVar(value=statuses[0])
        ttk.Combobox(win, textvariable=var, values=statuses, state="readonly",
                     justify="right", font=("Vazirmatn", 10)).pack(fill="x", padx=20)
        def save():
            ok, msg = database.update_order_status(order_id, var.get())
            if ok:
                win.destroy()
                self._load_orders()
            else:
                messagebox.showerror("خطا", msg, parent=win)
        tk.Button(win, text="ثبت وضعیت", command=save, bg=PLUM, fg="white",
                  relief="flat", font=("Vazirmatn", 10, "bold"), pady=8).pack(
                      fill="x", padx=20, pady=18)

    def show_stores(self):
        self._activate("stores")
        self._clear()
        self._header("مدیریت فروشگاه‌ها", "بررسی امکان مدیریت چند فروشگاه با ساختار فعلی دیتابیس")
        panel = tk.Frame(self.main, bg=PAPER, highlightbackground=LINE, highlightthickness=1)
        panel.pack(fill="x", pady=5)
        tk.Label(panel, text="ساختار فعلی store.db از مدیریت مستقل سه فروشگاه پشتیبانی نمی‌کند.",
                 bg=PAPER, fg=PLUM, font=("Vazirmatn", 14, "bold"),
                 anchor="e").pack(fill="x", padx=20, pady=(20, 8))
        tk.Label(panel,
                 text="در طرح موجود، جدول‌های users، categories، products، orders و order_items تعریف شده‌اند؛ "
                      "اما جدول stores و ستون store_id در products وجود ندارند. برای اینکه موجودی و کالاهای "
                      "هر فروشگاه با هم قاطی نشوند، این قابلیت را به‌صورت ظاهری یا با دادهٔ ساختگی فعال نکرده‌ام. "
                      "اضافه‌کردن آن به تغییر ساختار دیتابیس نیاز دارد و برخلاف شرط «عدم تغییر دیتابیس» است.",
                 bg=PAPER, fg=MUTED, font=("Vazirmatn", 10),
                 anchor="e", justify="right", wraplength=850).pack(
                     fill="x", padx=20, pady=(0, 20))


def build(app, user):
    """نقطه ورود پنل؛ از طریق on_login_success فراخوانی می‌شود."""
    dashboard = SellerDashboard(app, user)
    app.dashboard_view = dashboard.page
    app.dashboard_controller = dashboard
