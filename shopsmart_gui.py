"""ShopSmart desktop interface using shopsmart_core as its backend."""

import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime

import shopsmart_core as shop


COLORS = {
    "header": "#1A1A1A",
    "sidebar": "#EBEBEB",
    "workspace": "#F1F2F4",
    "card": "#FFFFFF",
    "border": "#E1E3E5",
    "green": "#008060",
    "green_hover": "#006E52",
    "dark_green": "#004C3F",
    "text": "#202223",
    "muted": "#6D7175",
    "low_bg": "#FFF4F4",
    "low_text": "#D72C0D",
    "normal_bg": "#E3F1DF",
    "normal_text": "#007F5F",
    "sidebar_text": "#5C6064",
    "sidebar_line": "#D8DADD",
}

ICONS = {
    "Analytics": "◈",
    "Products": "▦",
    "Sales / Billing": "↗",
    "Reports": "▤",
}


class ShopSmartApp:
    """Build the dashboard and connect its views to core functions."""

    def __init__(self, root):
        self.root = root
        self.products, self.sales = shop.load_data()
        self.cart = []
        self.active_view = "Analytics"

        root.title("ShopSmart")
        root.geometry("1150x720")
        root.minsize(900, 600)
        root.configure(bg=COLORS["workspace"])
        root.grid_rowconfigure(1, weight=1)
        root.grid_columnconfigure(0, weight=1)

        self._style()
        self._build_shell()
        self.show_view("Analytics")

    def _style(self):
        """Set the ttk colors and table appearance."""
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#FFFFFF", fieldbackground="#FFFFFF",
                        foreground=COLORS["text"], rowheight=30, bordercolor=COLORS["border"])
        style.configure("Treeview.Heading", background="#F6F6F7",
                        foreground=COLORS["text"], font=("Segoe UI", 9, "bold"), relief="flat")
        style.map("Treeview", background=[("selected", COLORS["green"])],
                  foreground=[("selected", "#FFFFFF")])
        style.configure("Primary.TButton", background=COLORS["green"],
                        foreground="#FFFFFF", padding=(12, 7), font=("Segoe UI", 9, "bold"))
        style.map("Primary.TButton", background=[("active", COLORS["green_hover"])])
        style.configure("Nav.TButton", anchor="w", padding=(14, 10),
                        background=COLORS["sidebar"], foreground=COLORS["text"])
        style.configure("ActiveNav.TButton", anchor="w", padding=(14, 10),
                        background="#FFFFFF", foreground=COLORS["green"],
                        font=("Segoe UI", 9, "bold"))
        style.configure("TButton", padding=(10, 7), font=("Segoe UI", 9))
        style.configure("TLabel", font=("Segoe UI", 9), foreground=COLORS["text"])
        style.configure("TEntry", padding=6)
        style.configure("TCombobox", padding=5)
        style.configure("Subtle.TButton", padding=(9, 7), foreground=COLORS["muted"])

    def _build_shell(self):
        """Create the header, navigation, and responsive workspace."""
        header = tk.Frame(self.root, bg=COLORS["header"], height=62)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_propagate(False)
        brand_mark = tk.Label(header, text="S", bg=COLORS["green"], fg="#FFFFFF",
                              font=("Segoe UI", 13, "bold"), width=2, height=1)
        brand_mark.pack(side="left", padx=(22, 10), pady=12)
        brand = tk.Frame(header, bg=COLORS["header"])
        brand.pack(side="left", pady=8)
        tk.Label(brand, text="ShopSmart", bg=COLORS["header"], fg="#FFFFFF",
                 font=("Segoe UI", 14, "bold")).pack(anchor="w")
        tk.Label(brand, text="RETAIL ADMIN", bg=COLORS["header"], fg="#AEB4B8",
                 font=("Segoe UI", 7, "bold")).pack(anchor="w")
        tk.Label(header, text="STORE MANAGEMENT", bg=COLORS["header"], fg="#AEB4B8",
                 font=("Segoe UI", 8, "bold")).pack(side="right", padx=24)

        shell = tk.Frame(self.root, bg=COLORS["workspace"])
        shell.grid(row=1, column=0, sticky="nsew")
        shell.grid_rowconfigure(0, weight=1)
        shell.grid_columnconfigure(1, weight=1)
        self.sidebar = tk.Frame(shell, bg=COLORS["sidebar"], width=190)
        self.sidebar.grid(row=0, column=0, sticky="ns")
        self.sidebar.grid_propagate(False)
        tk.Label(self.sidebar, text="WORKSPACE", bg=COLORS["sidebar"],
                 fg=COLORS["sidebar_text"], font=("Segoe UI", 8, "bold")).pack(
                     anchor="w", padx=20, pady=(24, 10))
        self.workspace = tk.Frame(shell, bg=COLORS["workspace"])
        self.workspace.grid(row=0, column=1, sticky="nsew", padx=24, pady=22)
        self.workspace.grid_rowconfigure(0, weight=1)
        self.workspace.grid_columnconfigure(0, weight=1)

        self.nav_buttons = {}
        for name in ("Analytics", "Products", "Sales / Billing", "Reports"):
            row = tk.Frame(self.sidebar, bg=COLORS["sidebar"])
            row.pack(fill="x", padx=9, pady=2)
            accent = tk.Frame(row, bg=COLORS["sidebar"], width=3)
            accent.pack(side="left", fill="y")
            button = ttk.Button(row, text=ICONS[name] + "    " + name, style="Nav.TButton",
                                command=lambda view=name: self.show_view(view))
            button.pack(side="left", fill="x", expand=True)
            self.nav_buttons[name] = (button, row, accent)
        tk.Frame(self.sidebar, bg=COLORS["sidebar_line"], height=1).pack(
            fill="x", padx=18, pady=(18, 12))
        tk.Label(self.sidebar, text="Inventory  ·  Sales  ·  Reports",
                 bg=COLORS["sidebar"], fg=COLORS["sidebar_text"],
                 font=("Segoe UI", 8)).pack(anchor="w", padx=18)

    def show_view(self, name):
        """Display a selected dashboard view."""
        self.active_view = name
        for view, (button, row, accent) in self.nav_buttons.items():
            active = view == name
            row.configure(bg="#FFFFFF" if active else COLORS["sidebar"])
            accent.configure(bg=COLORS["green"] if active else COLORS["sidebar"])
            button.configure(style="ActiveNav.TButton" if view == name else "Nav.TButton")
        for child in self.workspace.winfo_children():
            child.destroy()
        {"Analytics": self._analytics_view, "Products": self._products_view,
         "Sales / Billing": self._sales_view, "Reports": self._reports_view}[name]()

    def _heading(self, parent, title, subtitle, icon=None):
        """Add a page title and supporting text."""
        heading = tk.Frame(parent, bg=COLORS["workspace"])
        heading.pack(fill="x", anchor="w")
        if icon:
            tk.Label(heading, text=icon, bg=COLORS["workspace"], fg=COLORS["green"],
                     font=("Segoe UI Symbol", 19, "bold")).pack(side="left", padx=(0, 9))
        tk.Label(heading, text=title, bg=COLORS["workspace"], fg=COLORS["text"],
                 font=("Segoe UI", 20, "bold")).pack(side="left")
        tk.Label(parent, text=subtitle, bg=COLORS["workspace"], fg=COLORS["muted"],
                 font=("Segoe UI", 10)).pack(anchor="w", pady=(3, 16))

    def _card(self, parent, title=None, icon=None):
        """Create a white card with a subtle border."""
        frame = tk.Frame(parent, bg=COLORS["card"], highlightbackground=COLORS["border"],
                         highlightthickness=1, padx=18, pady=16)
        if title:
            label = (icon + "   " if icon else "") + title
            tk.Label(frame, text=label, bg=COLORS["card"], fg=COLORS["text"],
                     font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 12))
        return frame

    def _table(self, parent, columns, rows, low_stock=False, height=8,
               empty_text="Nothing to display yet."):
        """Build a scrollable table from backend-returned records."""
        holder = tk.Frame(parent, bg=COLORS["card"])
        holder.pack(fill="both", expand=True)
        tree = ttk.Treeview(holder, columns=[key for key, _, _ in columns],
                            show="headings", height=height, selectmode="browse")
        scrollbar = ttk.Scrollbar(holder, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        for key, label, width in columns:
            tree.heading(key, text=label)
            tree.column(key, width=width, anchor="w")
        tree.tag_configure("low", background=COLORS["low_bg"], foreground=COLORS["low_text"])
        tree.tag_configure("normal", background=COLORS["normal_bg"], foreground=COLORS["normal_text"])
        for row in rows:
            values = [row.get(key, "") for key, _, _ in columns]
            tag = ""
            if low_stock and "quantity" in row:
                tag = "low" if row["quantity"] < 10 else "normal"
            tree.insert("", "end", iid=str(row.get("id", "")) or None,
                        values=values, tags=(tag,) if tag else ())
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        tree.empty_label = tk.Label(holder, text=empty_text, bg=COLORS["card"],
                                    fg=COLORS["muted"], font=("Segoe UI", 10))
        self._refresh_empty_state(tree)
        return tree

    def _refresh_empty_state(self, tree):
        """Show a calm placeholder only while a table has no rows."""
        if tree.get_children():
            tree.empty_label.place_forget()
        else:
            tree.empty_label.place(relx=0.5, rely=0.5, anchor="center")

    def _product_rows(self, products):
        """Format product records for the inventory table."""
        return [
            {"id": p["id"], "name": p["name"], "category": p["category"],
             "price": f'₹{p["price"]:.2f}', "quantity": p["quantity"]}
            for p in products
        ]

    def _products_view(self):
        """Show inventory, search, category, stock, add, and update controls."""
        page = self.workspace
        self._heading(page, "Products", "Manage products in your store inventory.", ICONS["Products"])
        actions = tk.Frame(page, bg=COLORS["workspace"])
        actions.pack(fill="x", pady=(0, 12))

        tk.Label(actions, text="⌕", bg=COLORS["workspace"], fg=COLORS["muted"],
                 font=("Segoe UI Symbol", 13)).pack(side="left", padx=(0, 5))
        search = ttk.Entry(actions, width=24)
        search.pack(side="left", padx=(0, 8))
        search.bind("<Return>", lambda _event: self._search_products(search.get()))
        ttk.Button(actions, text="Search", command=lambda: self._search_products(search.get())).pack(side="left")
        ttk.Button(actions, text="↻  All products",
                   command=lambda: self._show_products(shop.inventory(self.products, "list"))).pack(side="left", padx=5)
        ttk.Button(actions, text="⚠  Low stock",
                   command=lambda: self._show_products(shop.inventory(self.products, "low"))).pack(side="left")
        ttk.Button(actions, text="＋  Add product", style="Primary.TButton",
                   command=self._add_product_dialog).pack(side="right")

        category_values = list(shop.inventory(self.products, "categories").keys())
        category = ttk.Combobox(actions, values=category_values, state="readonly", width=20)
        category.set("Filter by category")
        category.pack(side="left", padx=8)
        category.bind("<<ComboboxSelected>>", lambda _event: self._category_products(category.get()))

        card = self._card(page, "Product inventory", "▦")
        card.pack(fill="both", expand=True)
        self.product_table = self._table(
            card, [("id", "Product ID", 140), ("name", "Name", 220),
                   ("category", "Category", 170), ("price", "Price", 110),
                   ("quantity", "Quantity", 100)],
            self._product_rows(shop.inventory(self.products, "list")), low_stock=True, height=14,
            empty_text="No products yet. Add one to get started.")
        self.product_table.bind("<Double-1>", lambda _event: self._update_product_dialog())
        footer = tk.Frame(card, bg=COLORS["card"])
        footer.pack(fill="x", pady=(10, 0))
        ttk.Button(footer, text="✎  Update selected",
                   command=self._update_product_dialog).pack(side="right")

    def _show_products(self, products):
        """Replace the product table with the selected backend result."""
        self.product_table.delete(*self.product_table.get_children())
        for row in self._product_rows(products):
            tag = "low" if row["quantity"] < 10 else "normal"
            self.product_table.insert("", "end", iid=row["id"],
                                      values=[row[k] for k in ("id", "name", "category", "price", "quantity")],
                                      tags=(tag,))
        self._refresh_empty_state(self.product_table)

    def _search_products(self, text):
        """Search by delegating to the inventory backend."""
        self._show_products(shop.inventory(self.products, "search", query=text.strip()))

    def _category_products(self, name):
        """Filter products using the backend's category grouping."""
        if name not in shop.inventory(self.products, "categories"):
            self._show_products(shop.inventory(self.products, "list"))
            return
        groups = shop.inventory(self.products, "categories")
        self._show_products(groups.get(name, []))

    def _add_product_dialog(self):
        """Collect exactly the fields accepted by the backend add action."""
        self._product_form("Add product", ("id", "name", "category", "price", "quantity"))

    def _product_form(self, title, fields, product_id=None):
        """Show a small product form and call the matching inventory action."""
        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)
        form = tk.Frame(dialog, padx=20, pady=18)
        form.pack(fill="both", expand=True)
        entries = {}
        labels = {"id": "Product ID", "name": "Name", "category": "Category",
                  "price": "Price", "quantity": "Quantity"}
        start = 0
        if product_id is not None:
            tk.Label(form, text="Product ID").grid(row=0, column=0, sticky="w", pady=5)
            tk.Label(form, text=product_id).grid(row=0, column=1, sticky="w", pady=5)
            start = 1
        for row, field in enumerate(fields, start=start):
            tk.Label(form, text=labels[field]).grid(row=row, column=0, sticky="w", pady=5)
            entry = ttk.Entry(form, width=30)
            entry.grid(row=row, column=1, sticky="ew", padx=(12, 0), pady=5)
            entries[field] = entry
        form.grid_columnconfigure(1, weight=1)

        def save():
            try:
                if product_id is None:
                    product = {
                        "id": entries["id"].get().strip(),
                        "name": entries["name"].get().strip(),
                        "category": entries["category"].get().strip(),
                        "price": float(entries["price"].get()),
                        "quantity": int(entries["quantity"].get()),
                    }
                    shop.inventory(self.products, "add", product=product)
                else:
                    price_text = entries["price"].get().strip()
                    quantity_text = entries["quantity"].get().strip()
                    if not price_text and not quantity_text:
                        raise ValueError("Enter a price or quantity to update.")
                    shop.inventory(
                        self.products, "update", query=product_id,
                        price=float(price_text) if price_text else None,
                        quantity=int(quantity_text) if quantity_text else None,
                    )
                dialog.destroy()
                self.show_view("Products")
            except (ValueError, OSError) as error:
                messagebox.showerror("Could not save product", str(error), parent=dialog)

        ttk.Button(form, text="Save", style="Primary.TButton", command=save).grid(
            row=start + len(fields), column=1, sticky="e", pady=(12, 0))
        dialog.update_idletasks()
        x = self.root.winfo_rootx() + (self.root.winfo_width() - dialog.winfo_width()) // 2
        y = self.root.winfo_rooty() + (self.root.winfo_height() - dialog.winfo_height()) // 2
        dialog.geometry("+%d+%d" % (x, y))
        next(iter(entries.values())).focus_set()

    def _update_product_dialog(self):
        """Open the backend update form for the selected product."""
        selected = self.product_table.selection()
        if not selected:
            messagebox.showinfo("Select a product", "Choose a product row first.", parent=self.root)
            return
        self._product_form("Update product", ("price", "quantity"), selected[0])

    def _sales_view(self):
        """Show customer, cart, and checkout controls in two columns."""
        page = self.workspace
        self._heading(page, "Sales / Billing", "Create a bill and update inventory at checkout.",
                      ICONS["Sales / Billing"])
        columns = tk.Frame(page, bg=COLORS["workspace"])
        columns.pack(fill="both", expand=True)
        columns.grid_columnconfigure(0, weight=1)
        columns.grid_columnconfigure(1, weight=1)
        columns.grid_rowconfigure(0, weight=1)

        customer_card = self._card(columns, "Customer and purchase items", "🛍")
        customer_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        bill_card = self._card(columns, "Bill summary and checkout", "▤")
        bill_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        self.customer_entry = self._labeled_entry(customer_card, "Customer name")
        self.phone_entry = self._labeled_entry(customer_card, "Phone")
        tk.Label(customer_card, text="Product", bg=COLORS["card"]).pack(anchor="w", pady=(12, 4))
        self.product_options = {
            p["name"] + "  ·  " + p["id"]: p["id"] for p in self.products
        }
        self.cart_product = ttk.Combobox(
            customer_card, values=list(self.product_options), state="readonly")
        self.cart_product.pack(fill="x")
        self.cart_quantity = self._labeled_entry(customer_card, "Quantity", "1")
        tk.Label(customer_card, text="Stock is checked by the backend at checkout.",
                 bg=COLORS["card"], fg=COLORS["muted"],
                 font=("Segoe UI", 8)).pack(anchor="w", pady=(5, 0))
        ttk.Button(customer_card, text="＋  Add item to cart", command=self._add_cart_item).pack(
            anchor="e", pady=8)
        self.cart_table = self._table(
            customer_card, [("product", "Product", 230), ("quantity", "Quantity", 100)],
            [], height=8, empty_text="Your cart is empty.")
        tk.Label(bill_card, text="Discount (%)", bg=COLORS["card"]).pack(anchor="w")
        self.discount_entry = ttk.Entry(bill_card)
        self.discount_entry.insert(0, "0")
        self.discount_entry.pack(fill="x", pady=(4, 12))
        tk.Label(bill_card, text="Tax (%)", bg=COLORS["card"]).pack(anchor="w")
        self.tax_entry = ttk.Entry(bill_card)
        self.tax_entry.insert(0, "0")
        self.tax_entry.pack(fill="x", pady=(4, 14))
        tk.Label(bill_card, text="Subtotal, discount, tax, and final bill are calculated "
                 "by the backend after checkout.",
                 bg=COLORS["card"], fg=COLORS["muted"], wraplength=350,
                 justify="left").pack(anchor="w", pady=(0, 22))
        ttk.Button(bill_card, text="✓  Complete sale", style="Primary.TButton",
                   command=self._complete_sale).pack(anchor="e")

    def _labeled_entry(self, parent, label, default=""):
        """Add a labeled entry field to a card."""
        tk.Label(parent, text=label, bg=COLORS["card"]).pack(anchor="w", pady=(8, 4))
        entry = ttk.Entry(parent)
        if default:
            entry.insert(0, default)
        entry.pack(fill="x")
        return entry

    def _add_cart_item(self):
        """Add a selected product and quantity to the local checkout cart."""
        product_id = self.product_options.get(self.cart_product.get())
        try:
            quantity = int(self.cart_quantity.get())
            if not product_id:
                raise ValueError("Choose a product ID.")
            if quantity <= 0:
                raise ValueError("Quantity must be greater than zero.")
            self.cart.append((product_id, quantity))
            label = next(p["name"] for p in self.products if p["id"] == product_id)
            self.cart_table.insert("", "end", values=(label + " · " + product_id, quantity))
            self._refresh_empty_state(self.cart_table)
            self.cart_quantity.delete(0, "end")
            self.cart_quantity.insert(0, "1")
        except ValueError as error:
            messagebox.showerror("Invalid cart item", str(error), parent=self.root)

    def _complete_sale(self):
        """Call backend checkout and show the returned receipt."""
        try:
            bill = shop.checkout(
                self.products, self.sales, self.customer_entry.get().strip(),
                self.phone_entry.get().strip(), self.cart,
                float(self.discount_entry.get() or 0), float(self.tax_entry.get() or 0),
            )
        except (ValueError, OSError) as error:
            messagebox.showerror("Sale could not be completed", str(error), parent=self.root)
            return
        lines = [
            "Bill: " + bill["bill"],
            "Date: " + bill["date"],
            "Customer: " + bill["customer"] + " (" + bill["phone"] + ")",
            "",
        ]
        for item in bill["items"]:
            lines.append(item["name"] + " x " + str(item["quantity"]) +
                         " = ₹" + format(item["total"], ".2f"))
        lines.extend([
            "", "Subtotal: ₹" + format(bill["subtotal"], ".2f"),
            "Discount: ₹" + format(bill["discount"], ".2f"),
            "Tax: ₹" + format(bill["tax"], ".2f"),
            "Final bill: ₹" + format(bill["final"], ".2f"),
        ])
        self.cart = []
        messagebox.showinfo("Sale completed", "\n".join(lines), parent=self.root)
        self.show_view("Sales / Billing")

    def _analytics_view(self):
        """Display only metrics returned by backend analytics functions."""
        page = self.workspace
        self._heading(page, "Analytics", "Sales performance and inventory status.",
                      ICONS["Analytics"])
        stats = shop.analytics(self.sales)
        cards = tk.Frame(page, bg=COLORS["workspace"])
        cards.pack(fill="x", pady=(0, 14))
        for column in range(3):
            cards.grid_columnconfigure(column, weight=1)
        self._kpi(cards, 0, "Total sales revenue", "₹" + format(stats["revenue"], ".2f"), "₹")
        self._kpi(cards, 1, "Average bill amount", "₹" + format(stats["average"], ".2f"), "◷")
        self._kpi(cards, 2, "Highest revenue product", stats["highest"] or "No sales", "★")

        body = tk.Frame(page, bg=COLORS["workspace"])
        body.pack(fill="both", expand=True)
        for column in range(2):
            body.grid_columnconfigure(column, weight=1)
        for row in range(2):
            body.grid_rowconfigure(row, weight=1)
        top_card = self._card(body, "Top 3 best-selling products", "↗")
        top_card.grid(row=0, column=0, sticky="nsew", padx=(0, 7), pady=(0, 7))
        self._table(top_card, [("name", "Product", 220), ("units", "Units sold", 120)],
                    [{"name": name, "units": units} for name, units in stats["top"]],
                    height=4, empty_text="No sales have been recorded yet.")
        category_card = self._card(body, "Category-wise sales", "▦")
        category_card.grid(row=0, column=1, sticky="nsew", padx=(7, 0), pady=(0, 7))
        category_rows = [
            {"category": name, "units": values[0], "revenue": "₹" + format(values[1], ".2f")}
            for name, values in stats["categories"].items()
        ]
        self._table(category_card, [("category", "Category", 170),
                                    ("units", "Units sold", 100), ("revenue", "Revenue", 120)],
                    category_rows, height=4, empty_text="No category sales yet.")
        low_card = self._card(body, "Low-stock products", "⚠")
        low_card.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=(7, 0))
        self._table(low_card, [("id", "Product ID", 130), ("name", "Name", 220),
                               ("category", "Category", 170), ("quantity", "Quantity", 100)],
                    shop.inventory(self.products, "low"), low_stock=True, height=4,
                    empty_text="No low-stock products.")

    def _kpi(self, parent, column, label, value, icon):
        """Draw one metric card using the backend result."""
        card = self._card(parent)
        card.grid(row=0, column=column, sticky="ew", padx=5)
        tk.Label(card, text=icon + "   " + label, bg=COLORS["card"], fg=COLORS["muted"],
                 font=("Segoe UI", 9)).pack(anchor="w")
        tk.Label(card, text=value, bg=COLORS["card"], fg=COLORS["text"],
                 font=("Segoe UI", 17, "bold"), wraplength=280).pack(anchor="w", pady=(10, 0))

    def _reports_view(self):
        """Display the daily report and call the backend summary generator."""
        page = self.workspace
        self._heading(page, "Reports", "View sales for a date or generate the summary report.",
                      ICONS["Reports"])
        daily = self._card(page, "Daily sales report", "▤")
        daily.pack(fill="both", expand=True, pady=(0, 12))
        controls = tk.Frame(daily, bg=COLORS["card"])
        controls.pack(fill="x", pady=(0, 10))
        tk.Label(controls, text="Date (YYYY-MM-DD)", bg=COLORS["card"]).pack(side="left")
        self.report_date = ttk.Entry(controls, width=16)
        self.report_date.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.report_date.pack(side="left", padx=8)
        ttk.Button(controls, text="⌕  Run report", style="Primary.TButton",
                   command=self._daily_report).pack(side="left")
        self.report_date.bind("<Return>", lambda _event: self._daily_report())
        self.daily_total = tk.Label(daily, text="", bg=COLORS["card"],
                                    fg=COLORS["text"], font=("Segoe UI", 10, "bold"))
        self.daily_total.pack(anchor="w", pady=(0, 8))
        self.daily_table = self._table(
            daily, [("bill", "Bill number", 180), ("date", "Date", 120),
                    ("customer", "Customer", 180), ("subtotal", "Subtotal", 100),
                    ("discount", "Discount", 100), ("tax", "Tax", 90), ("final", "Final bill", 100)],
            [], height=8, empty_text="Choose a date and run the report.")
        summary = self._card(page, "Text summary report", "▧")
        summary.pack(fill="x")
        tk.Label(summary, text="Creates shopsmart_report.txt from the current backend data.",
                 bg=COLORS["card"], fg=COLORS["muted"]).pack(side="left")
        ttk.Button(summary, text="↗  Generate report", style="Primary.TButton",
                   command=self._write_report).pack(side="right")

    def _daily_report(self):
        """Show the exact transactions and revenue returned by the backend."""
        date = self.report_date.get().strip()
        try:
            if datetime.strptime(date, "%Y-%m-%d").strftime("%Y-%m-%d") != date:
                raise ValueError("Use the date format YYYY-MM-DD.")
            bills, revenue = shop.daily_report(self.sales, date)
        except ValueError as error:
            messagebox.showerror("Invalid date", str(error), parent=self.root)
            return
        self.daily_table.delete(*self.daily_table.get_children())
        for bill in bills:
            self.daily_table.insert("", "end", values=(
                bill["bill"], bill["date"], bill["customer"],
                "₹" + format(bill["subtotal"], ".2f"),
                "₹" + format(bill["discount"], ".2f"),
                "₹" + format(bill["tax"], ".2f"),
                "₹" + format(bill["final"], ".2f"),
            ))
        self._refresh_empty_state(self.daily_table)
        self.daily_total.configure(text="Total bills: " + str(len(bills)) +
                                   "    Total revenue: ₹" + format(revenue, ".2f"))

    def _write_report(self):
        """Generate the text report through the backend."""
        try:
            shop.write_report(self.products, self.sales)
        except OSError as error:
            messagebox.showerror("Report could not be saved", str(error), parent=self.root)
            return
        messagebox.showinfo("Report generated", "Saved shopsmart_report.txt", parent=self.root)


def main():
    """Start the dashboard after loading saved backend data."""
    root = tk.Tk()
    try:
        ShopSmartApp(root)
    except (OSError, ValueError) as error:
        messagebox.showerror("ShopSmart could not start", str(error), parent=root)
        root.destroy()
        return
    root.mainloop()


if __name__ == "__main__":
    main()
