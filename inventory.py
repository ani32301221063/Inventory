

# =============================================================================
# Inventory Management System - Modern Tkinter GUI
# Features: Add, View, Search, Update, Delete, Sell, Restock, Total Value
# Design: Dark theme with premium aesthetics
# =============================================================================

import tkinter as tk
from tkinter import ttk, messagebox

# ──────────────────────────────────────────────────────────────────────────────
# COLOUR PALETTE
# ──────────────────────────────────────────────────────────────────────────────
BG_DARK        = "#0f1117"
BG_PANEL       = "#1a1d2e"
BG_CARD        = "#222538"
ACCENT         = "#7c6af7"
ACCENT_HOVER   = "#9b8dfb"
ACCENT2        = "#4ecca3"
TEXT_PRIMARY   = "#e8eaf6"
TEXT_SECONDARY = "#9fa8da"
TEXT_MUTED     = "#5c6bc0"
RED            = "#ef5350"
RED_HOVER      = "#ff6b6b"
GREEN          = "#26c6da"
ORANGE         = "#ffa726"
BORDER         = "#2d3250"

FONT_TITLE  = ("Segoe UI", 22, "bold")
FONT_LABEL  = ("Segoe UI", 10)
FONT_ENTRY  = ("Segoe UI", 10)
FONT_BTN    = ("Segoe UI", 10, "bold")
FONT_STATUS = ("Segoe UI",  9, "italic")

# ──────────────────────────────────────────────────────────────────────────────
# DATA STORE
# ──────────────────────────────────────────────────────────────────────────────
inventory = {}


# ──────────────────────────────────────────────────────────────────────────────
# APPLICATION CLASS
# ──────────────────────────────────────────────────────────────────────────────
class InventoryApp:

    def __init__(self, root):
        self.root = root
        self.current_section = "view"
        self._build_root()
        self._build_sidebar()
        self._build_main_area()
        self._build_form_panel()
        self._build_table()
        self._build_statusbar()
        self.show_section("view")
        self.refresh_table()

    # ─── WINDOW SETUP ────────────────────────────────────────────────────────
    def _build_root(self):
        self.root.title("Inventory Management System")
        self.root.geometry("1100x680")
        self.root.minsize(900, 580)
        self.root.configure(bg=BG_DARK)
        self.root.update_idletasks()
        w, h = 1100, 680
        x = (self.root.winfo_screenwidth()  - w) // 2
        y = (self.root.winfo_screenheight() - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    # ─── SIDEBAR ─────────────────────────────────────────────────────────────
    def _build_sidebar(self):
        self.sidebar = tk.Frame(self.root, bg=BG_PANEL, width=200)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        logo_frame = tk.Frame(self.sidebar, bg=BG_PANEL, pady=20)
        logo_frame.pack(fill="x")
        tk.Label(logo_frame, text="\U0001f4e6", font=("Segoe UI", 28),
                 bg=BG_PANEL, fg=ACCENT).pack()
        tk.Label(logo_frame, text="Inventory", font=("Segoe UI", 13, "bold"),
                 bg=BG_PANEL, fg=TEXT_PRIMARY).pack()
        tk.Label(logo_frame, text="Management", font=("Segoe UI", 9),
                 bg=BG_PANEL, fg=TEXT_SECONDARY).pack()

        tk.Frame(self.sidebar, bg=BORDER, height=1).pack(fill="x", padx=15)

        self.nav_buttons = {}
        nav_items = [
            ("view",     "\U0001f4cb  View All"),
            ("add",      "\u2795  Add Product"),
            ("search",   "\U0001f50d  Search"),
            ("update",   "\u270f\ufe0f  Update"),
            ("delete",   "\U0001f5d1\ufe0f  Delete"),
            ("sell",     "\U0001f4b0  Sell"),
            ("restock",  "\U0001f4e5  Restock"),
            ("totalval", "\U0001f4ca  Total Value"),
        ]
        nav_container = tk.Frame(self.sidebar, bg=BG_PANEL)
        nav_container.pack(fill="both", expand=True, pady=10)

        for key, label in nav_items:
            btn = tk.Button(
                nav_container, text=label, anchor="w",
                font=("Segoe UI", 10, "bold"), bg=BG_PANEL, fg=TEXT_SECONDARY,
                relief="flat", bd=0, padx=18, pady=9, cursor="hand2",
                command=lambda k=key: self.show_section(k)
            )
            btn.pack(fill="x", padx=8, pady=1)
            btn._active = False
            btn.bind("<Enter>", lambda e, b=btn: b.config(
                bg="#252842", fg=TEXT_PRIMARY) if not b._active else None)
            btn.bind("<Leave>", lambda e, b=btn: b.config(
                bg=BG_PANEL, fg=TEXT_SECONDARY) if not b._active else None)
            self.nav_buttons[key] = btn

        tk.Frame(self.sidebar, bg=BORDER, height=1).pack(fill="x", padx=15)
        q = tk.Button(self.sidebar, text="\u23fb  Quit", anchor="w",
                      font=("Segoe UI", 10, "bold"), bg=BG_PANEL, fg=RED,
                      relief="flat", bd=0, padx=18, pady=10, cursor="hand2",
                      command=self.root.quit)
        q.pack(fill="x", padx=8, pady=8)
        q.bind("<Enter>", lambda e: q.config(bg="#2a1f2d"))
        q.bind("<Leave>", lambda e: q.config(bg=BG_PANEL))

    def _set_active_nav(self, key):
        for k, btn in self.nav_buttons.items():
            btn._active = (k == key)
            btn.config(bg=ACCENT if k == key else BG_PANEL,
                       fg="#fff" if k == key else TEXT_SECONDARY)

    # ─── MAIN AREA ───────────────────────────────────────────────────────────
    def _build_main_area(self):
        self.main_area = tk.Frame(self.root, bg=BG_DARK)
        self.main_area.pack(side="left", fill="both", expand=True)

        self.header_bar = tk.Frame(self.main_area, bg=BG_PANEL, height=60)
        self.header_bar.pack(fill="x")
        self.header_bar.pack_propagate(False)

        self.header_title = tk.Label(
            self.header_bar, text="All Products",
            font=FONT_TITLE, bg=BG_PANEL, fg=TEXT_PRIMARY)
        self.header_title.pack(side="left", padx=25, pady=12)

        self.header_badge = tk.Label(
            self.header_bar, text="0 items",
            font=FONT_LABEL, bg=ACCENT, fg="#fff", padx=10, pady=3)
        self.header_badge.pack(side="left", pady=20)

        self.content_frame = tk.Frame(self.main_area, bg=BG_DARK)
        self.content_frame.pack(fill="both", expand=True, padx=18, pady=12)

    # ─── FORM PANEL ──────────────────────────────────────────────────────────
    def _build_form_panel(self):
        self.form_frame = tk.Frame(self.content_frame, bg=BG_CARD, pady=14, padx=18)

        fields_frame = tk.Frame(self.form_frame, bg=BG_CARD)
        fields_frame.pack(fill="x")

        def make_field(parent, label_text, col):
            tk.Label(parent, text=label_text,
                     font=("Segoe UI", 9, "bold"),
                     bg=BG_CARD, fg=TEXT_SECONDARY).grid(
                         row=0, column=col, sticky="w", padx=(0, 24), pady=(4, 2))
            e = tk.Entry(parent, font=FONT_ENTRY, bg=BG_DARK, fg=TEXT_PRIMARY,
                         insertbackground=ACCENT, relief="flat", bd=0,
                         highlightthickness=1, highlightcolor=ACCENT,
                         highlightbackground=BORDER, width=22)
            e.grid(row=1, column=col, sticky="ew", padx=(0, 24), pady=(0, 6))
            return e

        self.entry_id    = make_field(fields_frame, "Product ID",   0)
        self.entry_name  = make_field(fields_frame, "Product Name", 1)
        self.entry_price = make_field(fields_frame, "Price (Rs.)",  2)
        self.entry_qty   = make_field(fields_frame, "Quantity",     3)

        for c in range(4):
            fields_frame.columnconfigure(c, weight=1)

        btn_row = tk.Frame(self.form_frame, bg=BG_CARD)
        btn_row.pack(fill="x", pady=(8, 0))

        self._action_buttons = {}
        hover_map = {
            ACCENT: ACCENT_HOVER, RED: RED_HOVER, ORANGE: "#ffb74d",
            GREEN: "#4dd0e1", ACCENT2: "#80deea",
            TEXT_MUTED: "#7986cb", BG_DARK: "#2d3250"
        }
        actions = [
            ("btn_add",     "+ Add",    ACCENT,     self.do_add),
            ("btn_search",  "Search",   TEXT_MUTED, self.do_search),
            ("btn_update",  "Update",   ORANGE,     self.do_update),
            ("btn_delete",  "Delete",   RED,        self.do_delete),
            ("btn_sell",    "Sell",     GREEN,      self.do_sell),
            ("btn_restock", "Restock",  ACCENT2,    self.do_restock),
            ("btn_clear",   "Clear",    BG_DARK,    self.clear_entries),
        ]
        for name, text, color, cmd in actions:
            btn = tk.Button(
                btn_row, text=text, font=("Segoe UI", 10, "bold"),
                bg=color, fg="#fff" if color != BG_DARK else TEXT_SECONDARY,
                relief="flat", bd=0, padx=14, pady=6, cursor="hand2",
                command=cmd)
            btn.pack(side="left", padx=(0, 8))
            h = hover_map.get(color, color)
            btn.bind("<Enter>", lambda e, b=btn, hc=h: b.config(bg=hc))
            btn.bind("<Leave>", lambda e, b=btn, bc=color: b.config(bg=bc))
            self._action_buttons[name] = btn

    # ─── TABLE ───────────────────────────────────────────────────────────────
    def _build_table(self):
        table_outer = tk.Frame(self.content_frame, bg=BG_CARD)
        table_outer.pack(fill="both", expand=True)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Inv.Treeview",
            background=BG_CARD, fieldbackground=BG_CARD,
            foreground=TEXT_PRIMARY, rowheight=30,
            font=("Consolas", 9), borderwidth=0)
        style.configure("Inv.Treeview.Heading",
            background=BG_PANEL, foreground=ACCENT,
            font=("Segoe UI", 10, "bold"), relief="flat")
        style.map("Inv.Treeview",
            background=[("selected", ACCENT)],
            foreground=[("selected", "#fff")])

        cols = ("ID", "Name", "Price (Rs.)", "Quantity", "Value (Rs.)", "Status")
        self.tree = ttk.Treeview(table_outer, columns=cols, show="headings",
                                  style="Inv.Treeview", selectmode="browse")

        col_cfg = {
            "ID":          (90,  "w"),
            "Name":        (200, "w"),
            "Price (Rs.)": (110, "e"),
            "Quantity":    (90,  "e"),
            "Value (Rs.)": (120, "e"),
            "Status":      (100, "w"),
        }
        for col in cols:
            w, a = col_cfg[col]
            self.tree.heading(col, text=col, anchor="w")
            self.tree.column(col, width=w, anchor=a, minwidth=60)

        vsb = ttk.Scrollbar(table_outer, orient="vertical",   command=self.tree.yview)
        hsb = ttk.Scrollbar(table_outer, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        table_outer.rowconfigure(0, weight=1)
        table_outer.columnconfigure(0, weight=1)

        self.tree.bind("<<TreeviewSelect>>", self._on_row_select)
        self.tree.tag_configure("odd",  background="#1e2236")
        self.tree.tag_configure("even", background=BG_CARD)
        self.tree.tag_configure("low",  background="#3b2020")
        self.tree.tag_configure("zero", background="#4a1515")

    # ─── STATUS BAR ──────────────────────────────────────────────────────────
    def _build_statusbar(self):
        self.status_bar = tk.Frame(self.root, bg=BG_PANEL, height=26)
        self.status_bar.pack(side="bottom", fill="x")
        self.status_var = tk.StringVar(value="Ready")
        tk.Label(self.status_bar, textvariable=self.status_var,
                 font=FONT_STATUS, bg=BG_PANEL, fg=TEXT_SECONDARY,
                 padx=14).pack(side="left")
        self.total_label = tk.Label(
            self.status_bar, text="",
            font=FONT_STATUS, bg=BG_PANEL, fg=ACCENT2, padx=14)
        self.total_label.pack(side="right")

    # ─── NAVIGATION ──────────────────────────────────────────────────────────
    SECTION_TITLES = {
        "view":     "All Products",
        "add":      "Add New Product",
        "search":   "Search Product",
        "update":   "Update Product",
        "delete":   "Delete Product",
        "sell":     "Sell Product",
        "restock":  "Restock Product",
        "totalval": "Total Inventory Value",
    }
    SECTION_FIELDS = {
        "view":     [],
        "add":      ["id", "name", "price", "qty"],
        "search":   ["id"],
        "update":   ["id", "name", "price", "qty"],
        "delete":   ["id"],
        "sell":     ["id", "qty"],
        "restock":  ["id", "qty"],
        "totalval": [],
    }

    def show_section(self, key):
        self._set_active_nav(key)
        self.current_section = key
        self.header_title.config(text=self.SECTION_TITLES.get(key, ""))
        if self.SECTION_FIELDS.get(key):
            self.form_frame.pack(fill="x", pady=(0, 10))
        else:
            self.form_frame.pack_forget()
        self.refresh_table()
        if key == "totalval":
            self.show_total_value()
        self.set_status("Section: " + self.SECTION_TITLES.get(key, ""))

    # ─── TABLE REFRESH ────────────────────────────────────────────────────────
    def refresh_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        if not inventory:
            self.header_badge.config(text="0 items")
            self.total_label.config(text="Total Inventory Value: Rs.0.00")
            return

        total_val = 0.0
        for idx, (pid, p) in enumerate(inventory.items()):
            val = p["price"] * p["quantity"]
            total_val += val
            status = (
                "Out of Stock" if p["quantity"] == 0
                else "Low Stock"  if p["quantity"] <= 5
                else "In Stock"
            )
            tag = (
                "zero" if p["quantity"] == 0
                else "low"  if p["quantity"] <= 5
                else "odd"  if idx % 2 else "even"
            )
            self.tree.insert("", "end", values=(
                pid, p["name"], f"{p['price']:.2f}",
                p["quantity"], f"{val:.2f}", status
            ), tags=(tag,))

        n = len(inventory)
        self.header_badge.config(text=f"{n} item{'s' if n != 1 else ''}")
        self.total_label.config(text=f"Total Inventory Value: Rs.{total_val:,.2f}")

    # ─── ROW SELECT ──────────────────────────────────────────────────────────
    def _on_row_select(self, event):
        sel = self.tree.selection()
        if not sel:
            return
        values = self.tree.item(sel[0], "values")
        if not values:
            return
        pid = values[0]
        p = inventory.get(pid)
        if not p:
            return
        self.entry_id.delete(0, tk.END);    self.entry_id.insert(0, pid)
        self.entry_name.delete(0, tk.END);  self.entry_name.insert(0, p["name"])
        self.entry_price.delete(0, tk.END); self.entry_price.insert(0, str(p["price"]))
        self.entry_qty.delete(0, tk.END);   self.entry_qty.insert(0, str(p["quantity"]))

    # ─── HELPERS ─────────────────────────────────────────────────────────────
    def clear_entries(self):
        for e in (self.entry_id, self.entry_name, self.entry_price, self.entry_qty):
            e.delete(0, tk.END)

    def set_status(self, msg):
        self.status_var.set(msg)

    def _get_id(self):
        return self.entry_id.get().strip().upper()

    def _get_name(self):
        return self.entry_name.get().strip()

    def _get_price(self):
        try:
            v = float(self.entry_price.get().strip())
            return v if v >= 0 else None
        except ValueError:
            return None

    def _get_qty(self):
        try:
            v = int(self.entry_qty.get().strip())
            return v if v >= 0 else None
        except ValueError:
            return None

    # ─── ADD ─────────────────────────────────────────────────────────────────
    def do_add(self):
        pid   = self._get_id()
        name  = self._get_name()
        price = self._get_price()
        qty   = self._get_qty()

        if not pid:
            return messagebox.showwarning("Validation", "Product ID cannot be empty.")
        if not name:
            return messagebox.showwarning("Validation", "Product Name cannot be empty.")
        if price is None:
            return messagebox.showwarning("Validation", "Enter a valid non-negative Price.")
        if qty is None:
            return messagebox.showwarning("Validation", "Enter a valid non-negative Quantity.")
        if pid in inventory:
            return messagebox.showwarning("Duplicate", f"Product ID '{pid}' already exists.")

        inventory[pid] = {"name": name, "price": price, "quantity": qty}
        self.refresh_table()
        self.clear_entries()
        self.set_status(f"Product '{name}' added with ID {pid}.")
        messagebox.showinfo("Success", f"Product '{name}' added successfully!")

    # ─── SEARCH ──────────────────────────────────────────────────────────────
    def do_search(self):
        pid = self._get_id()
        if not pid:
            return messagebox.showwarning("Validation", "Enter a Product ID to search.")

        for row in self.tree.get_children():
            if self.tree.item(row, "values")[0] == pid:
                self.tree.selection_set(row)
                self.tree.see(row)
                p = inventory[pid]
                val = p["price"] * p["quantity"]
                self.set_status(
                    f"Found: {pid} | {p['name']} | Rs.{p['price']:.2f} | Qty:{p['quantity']}")
                messagebox.showinfo("Product Found",
                    f"ID     : {pid}\n"
                    f"Name   : {p['name']}\n"
                    f"Price  : Rs.{p['price']:.2f}\n"
                    f"Qty    : {p['quantity']}\n"
                    f"Value  : Rs.{val:.2f}")
                return

        messagebox.showerror("Not Found", f"Product ID '{pid}' not found.")
        self.set_status(f"Product '{pid}' not found.")

    # ─── UPDATE ──────────────────────────────────────────────────────────────
    def do_update(self):
        pid = self._get_id()
        if not pid:
            return messagebox.showwarning("Validation", "Enter a Product ID to update.")
        if pid not in inventory:
            return messagebox.showerror("Not Found", f"Product ID '{pid}' not found.")

        name  = self._get_name()
        price = self._get_price()
        qty   = self._get_qty()

        p = inventory[pid]
        changed = []
        if name and name != p["name"]:
            p["name"] = name;    changed.append("Name")
        if price is not None and price != p["price"]:
            p["price"] = price;  changed.append("Price")
        if qty is not None and qty != p["quantity"]:
            p["quantity"] = qty; changed.append("Quantity")

        if not changed:
            return messagebox.showinfo("No Changes", "No fields were changed.")

        inventory[pid] = p
        self.refresh_table()
        self.set_status(f"Updated {pid}: {', '.join(changed)}.")
        messagebox.showinfo("Updated",
            f"Product '{pid}' updated.\nChanged: {', '.join(changed)}")

    # ─── DELETE ──────────────────────────────────────────────────────────────
    def do_delete(self):
        pid = self._get_id()
        if not pid:
            return messagebox.showwarning("Validation", "Enter a Product ID to delete.")
        if pid not in inventory:
            return messagebox.showerror("Not Found", f"Product ID '{pid}' not found.")

        name = inventory[pid]["name"]
        if messagebox.askyesno("Confirm Delete",
                               f"Delete '{name}' ({pid})?\nThis cannot be undone."):
            del inventory[pid]
            self.refresh_table()
            self.clear_entries()
            self.set_status(f"Product '{pid}' deleted.")
            messagebox.showinfo("Deleted", f"Product '{name}' deleted successfully.")

    # ─── SELL ────────────────────────────────────────────────────────────────
    def do_sell(self):
        pid = self._get_id()
        qty = self._get_qty()

        if not pid:
            return messagebox.showwarning("Validation", "Enter a Product ID.")
        if pid not in inventory:
            return messagebox.showerror("Not Found", f"Product ID '{pid}' not found.")
        if qty is None or qty <= 0:
            return messagebox.showwarning("Validation",
                "Enter a valid positive Quantity to sell.")

        p = inventory[pid]
        if p["quantity"] == 0:
            return messagebox.showerror("Out of Stock",
                f"'{p['name']}' is out of stock!")
        if qty > p["quantity"]:
            return messagebox.showerror("Insufficient Stock",
                f"Only {p['quantity']} unit(s) available for '{p['name']}'.")

        p["quantity"] -= qty
        sale_val = qty * p["price"]
        inventory[pid] = p
        self.refresh_table()
        self.clear_entries()
        self.set_status(
            f"Sold {qty} unit(s) of '{p['name']}'. Sale: Rs.{sale_val:.2f}")
        messagebox.showinfo("Sale Recorded",
            f"Sold {qty} unit(s) of '{p['name']}'\n"
            f"Sale Value : Rs.{sale_val:.2f}\n"
            f"Remaining  : {p['quantity']} unit(s)")

    # ─── RESTOCK ─────────────────────────────────────────────────────────────
    def do_restock(self):
        pid = self._get_id()
        qty = self._get_qty()

        if not pid:
            return messagebox.showwarning("Validation", "Enter a Product ID.")
        if pid not in inventory:
            return messagebox.showerror("Not Found", f"Product ID '{pid}' not found.")
        if qty is None or qty <= 0:
            return messagebox.showwarning("Validation",
                "Enter a valid positive Quantity to add.")

        p = inventory[pid]
        p["quantity"] += qty
        inventory[pid] = p
        self.refresh_table()
        self.clear_entries()
        self.set_status(
            f"Restocked '{p['name']}' by {qty} units. New stock: {p['quantity']}")
        messagebox.showinfo("Restocked",
            f"Restocked '{p['name']}' by {qty} unit(s).\n"
            f"New Stock: {p['quantity']} unit(s)")

    # ─── TOTAL VALUE ─────────────────────────────────────────────────────────
    def show_total_value(self):
        if not inventory:
            messagebox.showinfo("Total Value", "Inventory is empty.")
            return
        total = sum(p["price"] * p["quantity"] for p in inventory.values())
        messagebox.showinfo("Total Inventory Value",
            f"Total Products : {len(inventory)}\n"
            f"Total Value    : Rs.{total:,.2f}")


# ──────────────────────────────────────────────────────────────────────────────
# ENTRY POINT
# ──────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app  = InventoryApp(root)
    root.mainloop()