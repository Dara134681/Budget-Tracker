"""
CodeSmart Smart Budget Tracker — Tkinter Desktop Version
Converted from: index.html / style.css / script.js

Colors below are copied 1:1 from the original style.css :root variables,
so the desktop app looks like the same dark-mode dashboard.
"""

import json
import os
import time
import tkinter as tk
from tkinter import font as tkfont

# ==========================================================================
# 1. COLORS — copied directly from the CSS :root custom properties
# ==========================================================================
BG_DARK = "#0f172a"
PANEL_DARK = "#1e293b"
BORDER_DARK = "#334155"
TEXT_MAIN = "#f8fafc"
TEXT_MUTED = "#94a3b8"

COLOR_BUDGET = "#38bdf8"
COLOR_SPENT = "#fb7185"
COLOR_BALANCE = "#4ade80"
COLOR_DANGER = "#ef4444"

BTN_BLUE = "#2563eb"
BTN_BLUE_HOVER = "#1d4ed8"
BTN_GREEN = "#059669"
BTN_GREEN_HOVER = "#047857"

CATEGORIES = ["Food", "Utilities", "Entertainment", "Transport", "Other"]

# JSON file replaces localStorage — same idea, different storage medium.
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "budget_data.json")


# ==========================================================================
# 2. STATE LOGIC (JSON file replaces localStorage)
# ==========================================================================
def load_data():
    """Equivalent of: JSON.parse(localStorage.getItem('expensesArray')) || []"""
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as f:
                data = json.load(f)
                return data.get("monthlyBudget", 0.0), data.get("expensesArray", [])
        except (json.JSONDecodeError, OSError):
            pass
    return 0.0, []


def save_data():
    """Equivalent of: localStorage.setItem(...)"""
    with open(DATA_FILE, "w") as f:
        json.dump({"monthlyBudget": monthly_budget, "expensesArray": expenses_array}, f, indent=2)


monthly_budget, expenses_array = load_data()


# ==========================================================================
# 3. MAIN WINDOW SETUP
# ==========================================================================
root = tk.Tk()
root.title("Dar-a's Amazing Budget Tracker")
root.configure(bg=BG_DARK)
root.geometry("950x750")
root.minsize(700, 400)  # low minsize is now safe — the page scrolls instead of clipping

font_h1 = tkfont.Font(family="Segoe UI", size=20, weight="bold")
font_h2 = tkfont.Font(family="Segoe UI", size=13, weight="bold")
font_label = tkfont.Font(family="Segoe UI", size=9, weight="bold")
font_value = tkfont.Font(family="Segoe UI", size=20, weight="bold")
font_normal = tkfont.Font(family="Segoe UI", size=10)
font_bold = tkfont.Font(family="Segoe UI", size=10, weight="bold")


def make_placeholder_entry(parent, placeholder_text, **kwargs):
    """
    Tkinter Entry has no native 'placeholder' attribute (unlike HTML's
    placeholder=""), so this simulates it: show muted hint text, clear it
    on focus, restore it if the user leaves the field empty.
    """
    e = tk.Entry(parent, bg=kwargs.pop("bg", BG_DARK), fg=TEXT_MUTED,
                 insertbackground=TEXT_MAIN, relief="flat", font=font_normal,
                 highlightthickness=1, highlightbackground=BORDER_DARK,
                 highlightcolor=COLOR_BUDGET, **kwargs)
    e.insert(0, placeholder_text)
    e._is_placeholder = True
    e._placeholder_text = placeholder_text

    def on_focus_in(_event):
        if e._is_placeholder:
            e.delete(0, tk.END)
            e.configure(fg=TEXT_MAIN)
            e._is_placeholder = False

    def on_focus_out(_event):
        if not e.get():
            e.insert(0, placeholder_text)
            e.configure(fg=TEXT_MUTED)
            e._is_placeholder = True

    e.bind("<FocusIn>", on_focus_in)
    e.bind("<FocusOut>", on_focus_out)
    return e


def get_entry_value(entry):
    """Returns '' if the entry is still showing its placeholder, else the real text."""
    return "" if getattr(entry, "_is_placeholder", False) else entry.get().strip()


def clear_entry(entry):
    """Empties the field and restores its placeholder, mirroring form.reset()."""
    entry.delete(0, tk.END)
    entry.insert(0, entry._placeholder_text)
    entry.configure(fg=TEXT_MUTED)
    entry._is_placeholder = True


def add_hover(widget, normal_bg, hover_bg):
    """Small helper to mimic CSS button:hover background transitions."""
    widget.bind("<Enter>", lambda e: widget.configure(bg=hover_bg))
    widget.bind("<Leave>", lambda e: widget.configure(bg=normal_bg))


# ==========================================================================
# 4. LAYOUT — budget-container
# ==========================================================================
# The whole page lives inside a scrollable Canvas. This is what the original
# CSS got "for free" from the browser (a page that scrolls if content is
# taller than the viewport) — Tkinter windows don't auto-scroll, so without
# this wrapper, content taller than the window is simply cut off with no
# way to reach it (which is exactly the bug you ran into).
page_canvas = tk.Canvas(root, bg=BG_DARK, highlightthickness=0)
page_scrollbar = tk.Scrollbar(root, orient="vertical", command=page_canvas.yview)
page_canvas.configure(yscrollcommand=page_scrollbar.set)

page_canvas.pack(side="left", fill="both", expand=True)
page_scrollbar.pack(side="right", fill="y")

outer_container = tk.Frame(page_canvas, bg=BG_DARK)
container_window = page_canvas.create_window((0, 0), window=outer_container, anchor="nw")


def _on_container_configure(event):
    page_canvas.configure(scrollregion=page_canvas.bbox("all"))


def _on_canvas_resize(event):
    # Keep the inner frame the same width as the visible canvas so widgets
    # like Entry/Button can still stretch edge-to-edge with fill="x".
    page_canvas.itemconfigure(container_window, width=event.width)


outer_container.bind("<Configure>", _on_container_configure)
page_canvas.bind("<Configure>", _on_canvas_resize)


def _on_page_mousewheel(event):
    page_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")


# Bound at the page-canvas level (not bind_all) so it only fires when the
# cursor isn't over the expense-history list, which has its own local
# scroll handler further down that takes precedence there.
page_canvas.bind("<MouseWheel>", _on_page_mousewheel)

container = tk.Frame(outer_container, bg=BG_DARK)
container.pack(fill="both", expand=True, padx=40, pady=30)

tk.Label(container, text="Dar-a's Amazing Financial Dashboard", font=font_h1,
          bg=BG_DARK, fg=TEXT_MAIN).pack(anchor="w", pady=(0, 20))

# --- budget-setup row ---
budget_setup = tk.Frame(container, bg=BG_DARK)
budget_setup.pack(fill="x", pady=(0, 25))

budget_input = make_placeholder_entry(budget_setup, "Set Monthly Budget (£)", bg=PANEL_DARK)
budget_input.pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 10))

set_budget_btn = tk.Button(budget_setup, text="Update Budget", bg=BTN_BLUE, fg="white",
                            activebackground=BTN_BLUE_HOVER, activeforeground="white",
                            relief="flat", font=font_bold, cursor="hand2", padx=20, pady=8,
                            command=lambda: handle_budget_update())
set_budget_btn.pack(side="left")
add_hover(set_budget_btn, BTN_BLUE, BTN_BLUE_HOVER)

# --- dashboard cards ---
dashboard = tk.Frame(container, bg=BG_DARK)
dashboard.pack(fill="x", pady=(0, 30))
for i in range(3):
    dashboard.columnconfigure(i, weight=1, uniform="card")

def make_card(parent, title, color, col):
    card = tk.Frame(parent, bg=PANEL_DARK, highlightbackground=BORDER_DARK,
                     highlightthickness=1, bd=0)
    card.grid(row=0, column=col, sticky="nsew", padx=8)
    tk.Label(card, text=title.upper(), font=font_label, bg=PANEL_DARK,
              fg=TEXT_MUTED).pack(anchor="w", padx=20, pady=(18, 6))
    value_lbl = tk.Label(card, text="£0.00", font=font_value, bg=PANEL_DARK, fg=color)
    value_lbl.pack(anchor="w", padx=20, pady=(0, 18))
    return value_lbl

total_budget_lbl = make_card(dashboard, "Total Budget", COLOR_BUDGET, 0)
total_spent_lbl = make_card(dashboard, "Total Spent", COLOR_SPENT, 1)
remaining_balance_lbl = make_card(dashboard, "Remaining Balance", COLOR_BALANCE, 2)

# --- main-grid: form-section + history-section ---
main_grid = tk.Frame(container, bg=BG_DARK)
main_grid.pack(fill="both", expand=True)
main_grid.columnconfigure(0, weight=1)
main_grid.columnconfigure(1, weight=1)
main_grid.rowconfigure(0, weight=1)

form_section = tk.Frame(main_grid, bg=PANEL_DARK, highlightbackground=BORDER_DARK,
                         highlightthickness=1)
form_section.grid(row=0, column=0, sticky="nsew", padx=(0, 15))

history_section = tk.Frame(main_grid, bg=PANEL_DARK, highlightbackground=BORDER_DARK,
                            highlightthickness=1)
history_section.grid(row=0, column=1, sticky="nsew")

# ---- Form section contents ----
form_inner = tk.Frame(form_section, bg=PANEL_DARK)
form_inner.pack(fill="both", expand=True, padx=25, pady=25)

tk.Label(form_inner, text="Log New Expense", font=font_h2, bg=PANEL_DARK,
          fg=TEXT_MAIN).pack(anchor="w", pady=(0, 15))
tk.Frame(form_inner, bg=BORDER_DARK, height=2).pack(fill="x", pady=(0, 20))


def field_label(parent, text):
    tk.Label(parent, text=text, font=font_label, bg=PANEL_DARK, fg=TEXT_MUTED).pack(anchor="w", pady=(0, 6))


field_label(form_inner, "Expense Name")
expense_name_input = make_placeholder_entry(form_inner, "e.g., Groceries, Bills, Cinema")
expense_name_input.pack(fill="x", ipady=8, pady=(0, 18))

field_label(form_inner, "Amount (£)")
expense_amount_input = make_placeholder_entry(form_inner, "0.00")
expense_amount_input.pack(fill="x", ipady=8, pady=(0, 18))

field_label(form_inner, "Category")
CATEGORY_PLACEHOLDER = "Select a category..."
# The original <select> starts on a disabled placeholder option, forcing an
# explicit choice — required=true in the HTML. We mirror that here instead
# of defaulting to a real category, so an unselected category is rejected
# by handle_add_expense() below just like the browser would reject it.
category_var = tk.StringVar(value=CATEGORY_PLACEHOLDER)
category_menu = tk.OptionMenu(form_inner, category_var, *CATEGORIES)
category_menu.configure(bg=BG_DARK, fg=TEXT_MAIN, relief="flat", font=font_normal,
                         highlightthickness=1, highlightbackground=BORDER_DARK,
                         activebackground=BORDER_DARK, activeforeground=TEXT_MAIN, anchor="w")
category_menu["menu"].configure(bg=PANEL_DARK, fg=TEXT_MAIN)
category_menu.pack(fill="x", ipady=6, pady=(0, 22))

submit_btn = tk.Button(form_inner, text="Add Expense", bg=BTN_GREEN, fg="white",
                        activebackground=BTN_GREEN_HOVER, activeforeground="white",
                        relief="flat", font=font_bold, cursor="hand2", pady=10,
                        command=lambda: handle_add_expense())
submit_btn.pack(fill="x")
add_hover(submit_btn, BTN_GREEN, BTN_GREEN_HOVER)

# Small status line — the original relies on the browser's native HTML5
# validation popups (required, min="0.01") to explain a blocked submit.
# Tkinter has no equivalent, so this label surfaces the same feedback.
form_status_lbl = tk.Label(form_inner, text="", font=("Segoe UI", 9), bg=PANEL_DARK,
                             fg=COLOR_DANGER, wraplength=300, justify="left")
form_status_lbl.pack(anchor="w", pady=(10, 0))

# ---- History section contents (scrollable list) ----
history_inner = tk.Frame(history_section, bg=PANEL_DARK)
history_inner.pack(fill="both", expand=True, padx=25, pady=25)

tk.Label(history_inner, text="Expense Ledger History", font=font_h2, bg=PANEL_DARK,
          fg=TEXT_MAIN).pack(anchor="w", pady=(0, 15))
tk.Frame(history_inner, bg=BORDER_DARK, height=2).pack(fill="x", pady=(0, 15))

list_canvas = tk.Canvas(history_inner, bg=PANEL_DARK, highlightthickness=0)
list_scrollbar = tk.Scrollbar(history_inner, orient="vertical", command=list_canvas.yview)
expense_list_frame = tk.Frame(list_canvas, bg=PANEL_DARK)

expense_list_frame.bind(
    "<Configure>", lambda e: list_canvas.configure(scrollregion=list_canvas.bbox("all"))
)
list_canvas.create_window((0, 0), window=expense_list_frame, anchor="nw")
list_canvas.configure(yscrollcommand=list_scrollbar.set)

list_canvas.pack(side="left", fill="both", expand=True)
list_scrollbar.pack(side="right", fill="y")


def on_list_mousewheel(event):
    list_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
    return "break"  # stop the event from also bubbling up to the page-level scroll handler


def _bind_list_scroll(_event):
    list_canvas.bind_all("<MouseWheel>", on_list_mousewheel)


def _unbind_list_scroll(_event):
    list_canvas.bind_all("<MouseWheel>", _on_page_mousewheel)


# Only take over scrolling while the cursor is actually over the expense
# list — otherwise scrolling the rest of the page would be stuck.
list_canvas.bind("<Enter>", _bind_list_scroll)
list_canvas.bind("<Leave>", _unbind_list_scroll)


# ==========================================================================
# 5. RENDER PIPELINE — mirrors updateDashboardUI() from script.js
# ==========================================================================
def update_dashboard_ui():
    # Math 1: Sum all expense amounts (like expensesArray.reduce(...))
    total_spent = sum(item["amount"] for item in expenses_array)

    # Math 2: Subtract expenditure from allowance
    remaining_balance = monthly_budget - total_spent

    total_budget_lbl.configure(text=f"£{monthly_budget:.2f}")
    total_spent_lbl.configure(text=f"£{total_spent:.2f}")
    remaining_balance_lbl.configure(text=f"£{remaining_balance:.2f}")

    # VISUAL ALERT TRIGGER — only the amount text turns danger-red,
    # matching ".card.danger p { color: var(--color-danger) !important; }"
    if remaining_balance < 0:
        remaining_balance_lbl.configure(fg=COLOR_DANGER)
    else:
        remaining_balance_lbl.configure(fg=COLOR_BALANCE)

    # Clear ledger viewport, then rebuild rows (like expenseList.innerHTML = '')
    for widget in expense_list_frame.winfo_children():
        widget.destroy()

    if not expenses_array:
        tk.Label(expense_list_frame, text="No expenses logged yet — fill out the form\non the left and click \"Add Expense\".",
                  font=font_normal, bg=PANEL_DARK, fg=TEXT_MUTED, justify="left").pack(
            anchor="w", padx=4, pady=20)
        return

    for expense in expenses_array:
        row = tk.Frame(expense_list_frame, bg=BG_DARK, highlightbackground=BORDER_DARK,
                        highlightthickness=1)
        row.pack(fill="x", pady=(0, 10))

        info = tk.Frame(row, bg=BG_DARK)
        info.pack(side="left", fill="x", expand=True, padx=15, pady=12)
        tk.Label(info, text=expense["name"], font=font_bold, bg=BG_DARK,
                  fg=TEXT_MAIN).pack(anchor="w")
        tag = tk.Label(info, text=expense["category"], font=("Segoe UI", 8), bg=BORDER_DARK,
                        fg=TEXT_MUTED, padx=6, pady=1)
        tag.pack(anchor="w", pady=(3, 0))

        cost_box = tk.Frame(row, bg=BG_DARK)
        cost_box.pack(side="right", padx=15, pady=12)
        tk.Label(cost_box, text=f"£{expense['amount']:.2f}", font=font_bold, bg=BG_DARK,
                  fg=COLOR_SPENT).pack(side="left", padx=(0, 15))

        del_btn = tk.Button(cost_box, text="×", bg=BG_DARK, fg=TEXT_MUTED, relief="flat",
                             font=("Segoe UI", 12), cursor="hand2", bd=0,
                             command=lambda eid=expense["id"]: delete_expense(eid))
        del_btn.pack(side="left")
        del_btn.bind("<Enter>", lambda e, b=del_btn: b.configure(fg=COLOR_DANGER))
        del_btn.bind("<Leave>", lambda e, b=del_btn: b.configure(fg=TEXT_MUTED))


# ==========================================================================
# 6. CRUD CONTROLLERS — mirror handleBudgetUpdate / handleAddExpense / deleteExpense
# ==========================================================================
def handle_budget_update():
    global monthly_budget
    raw_value = get_entry_value(budget_input)
    try:
        value = float(raw_value)
    except ValueError:
        form_status_lbl.configure(text="")  # this field has its own card area; keep silent like original
        return
    if value < 0:
        return

    monthly_budget = value
    clear_entry(budget_input)
    save_data()
    update_dashboard_ui()


def handle_add_expense():
    name = get_entry_value(expense_name_input)
    amount_raw = get_entry_value(expense_amount_input)
    category = category_var.get()

    if not name:
        form_status_lbl.configure(text="Please enter an expense name.")
        return

    try:
        amount = float(amount_raw)
    except ValueError:
        form_status_lbl.configure(text="Please enter a valid amount.")
        return

    if amount < 0.01:
        # Mirrors the HTML input's min="0.01" attribute
        form_status_lbl.configure(text="Amount must be at least £0.01.")
        return

    if category == CATEGORY_PLACEHOLDER:
        # Mirrors the HTML <select required> with a disabled placeholder option
        form_status_lbl.configure(text="Please select a category.")
        return

    new_expense = {
        "id": int(time.time() * 1000),  # high-precision timestamp, like Date.now()
        "name": name,
        "amount": amount,
        "category": category,
    }
    expenses_array.append(new_expense)
    save_data()
    update_dashboard_ui()

    # Reset fields back to clean placeholder states (like expenseForm.reset())
    clear_entry(expense_name_input)
    clear_entry(expense_amount_input)
    category_var.set(CATEGORY_PLACEHOLDER)
    form_status_lbl.configure(text="")


def delete_expense(target_id):
    global expenses_array
    expenses_array = [e for e in expenses_array if e["id"] != target_id]
    save_data()
    update_dashboard_ui()


# ==========================================================================
# 7. INITIALIZE — fire once on startup to render any pre-saved data
# ==========================================================================
update_dashboard_ui()

root.mainloop()