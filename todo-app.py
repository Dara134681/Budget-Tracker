"""
To-Do List App — Python Edition
CodeSmart Academy

A beginner-friendly desktop to-do list built with tkinter (Python's
built-in GUI toolkit — no extra installs needed for the interface itself).

Teaching Concepts covered:
    - Lists of dictionaries (each task is a dictionary: {"text": ..., "done": ...})
    - Functions that read, modify, and re-draw the screen
    - Saving and loading data with Python's built-in `json` module,
      so tasks aren't lost when the app closes
    - Event handling (button clicks, Enter key, checkbox-style toggles)

Run it with:  python todo_app.py
(No extra libraries required — everything used here is part of core Python.)
"""

import json
import os
import tkinter as tk
from tkinter import font

# ------------------------------------------------------------------
# Teaching Concept: we save tasks in a file next to this script, so
# closing and reopening the app doesn't erase anyone's to-do list.
# This is the same idea as "Favorites saved to a file" from the
# weather app's feature list — just applied to a whole list of items.
# ------------------------------------------------------------------
SAVE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tasks.json")

tasks = []  # Each task looks like: {"text": "Feed the cat", "done": False}


def load_tasks():
    """Reads tasks.json from disk, if it exists, into the `tasks` list."""
    global tasks
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as file:
                tasks = json.load(file)
        except (json.JSONDecodeError, OSError):
            # If the file is missing, empty, or corrupted, just start fresh
            # instead of crashing the whole app.
            tasks = []
    else:
        tasks = []


def save_tasks():
    """Writes the current `tasks` list to tasks.json."""
    with open(SAVE_FILE, "w", encoding="utf-8") as file:
        json.dump(tasks, file, indent=2)


def add_task(event=None):
    """
    Reads whatever the student typed, adds it as a new task, and
    refreshes the screen. `event=None` lets this same function be used
    both by the Add button AND by pressing Enter in the entry box.
    """
    text = task_entry.get().strip()
    if not text:
        return  # Ignore empty submissions — nothing to add

    tasks.append({"text": text, "done": False})
    save_tasks()
    task_entry.delete(0, tk.END)
    refresh_task_list()


def toggle_task(index):
    """Flips a task between done and not-done when its checkbox is clicked."""
    tasks[index]["done"] = not tasks[index]["done"]
    save_tasks()
    refresh_task_list()


def delete_task(index):
    """Removes one task from the list entirely."""
    del tasks[index]
    save_tasks()
    refresh_task_list()


def clear_completed():
    """
    Teaching Concept: list comprehensions are a very 'Python' way to
    build a new filtered list. This keeps only the tasks that are NOT done.
    """
    global tasks
    tasks = [task for task in tasks if not task["done"]]
    save_tasks()
    refresh_task_list()


def refresh_task_list():
    """
    Clears every task row currently on screen and rebuilds them from
    the `tasks` list. This 'wipe and redraw' pattern is common in GUI
    programming — it's much simpler than trying to carefully update
    only the rows that changed.
    """
    for widget in task_list_frame.winfo_children():
        widget.destroy()

    if not tasks:
        empty_label = tk.Label(
            task_list_frame, text="No tasks yet — add one above!",
            font=body_font, fg="#a0a7b4", bg="white"
        )
        empty_label.pack(pady=20)
    else:
        for index, task in enumerate(tasks):
            build_task_row(index, task)

    update_counter()
    # Keep the scroll region in sync with the (possibly new) content size
    task_list_frame.update_idletasks()
    task_canvas.configure(scrollregion=task_canvas.bbox("all"))


def build_task_row(index, task):
    """Builds one row: a checkbox-style button, the task text, and a delete button."""
    row = tk.Frame(task_list_frame, bg="white")
    row.pack(fill="x", pady=4)

    checkbox_symbol = "\u2611" if task["done"] else "\u2610"  # ☑ or ☐
    checkbox_button = tk.Button(
        row, text=checkbox_symbol, font=("Segoe UI", 13),
        bg="white", relief="flat", bd=0, cursor="hand2",
        activebackground="white",
        command=lambda i=index: toggle_task(i),
    )
    checkbox_button.pack(side="left", padx=(0, 8))

    text_color = "#a0a7b4" if task["done"] else "#4c5a71"
    task_label = tk.Label(
        row, text=task["text"], font=body_font, fg=text_color, bg="white",
        anchor="w", justify="left", wraplength=230,
    )
    if task["done"]:
        task_label.config(font=strikethrough_font)
    task_label.pack(side="left", fill="x", expand=True)

    delete_button = tk.Button(
        row, text="\u2715", font=("Segoe UI", 10), fg="#e74c3c", bg="white",
        relief="flat", bd=0, cursor="hand2", activebackground="white",
        command=lambda i=index: delete_task(i),
    )
    delete_button.pack(side="right")


def update_counter():
    total = len(tasks)
    completed = sum(1 for task in tasks if task["done"])
    if total == 0:
        counter_label.config(text="")
    else:
        counter_label.config(text=f"{completed} of {total} tasks completed")


def on_mousewheel(event):
    """Cross-platform mouse-wheel scrolling for the task list."""
    if event.num == 4:      # Linux scroll up
        task_canvas.yview_scroll(-1, "units")
    elif event.num == 5:    # Linux scroll down
        task_canvas.yview_scroll(1, "units")
    else:                   # Windows / macOS
        task_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")


# ====================================================================
# Build the window
# ====================================================================
load_tasks()

root = tk.Tk()
root.title("To-Do List")
root.geometry("420x560")
root.configure(bg="#8ec5ff")
root.resizable(False, False)

title_font = font.Font(family="Segoe UI", size=20, weight="bold")
body_font = font.Font(family="Segoe UI", size=12)
strikethrough_font = font.Font(family="Segoe UI", size=12, overstrike=True)
small_font = font.Font(family="Segoe UI", size=10)

card = tk.Frame(root, bg="white", padx=25, pady=25)
card.place(relx=0.5, rely=0.5, anchor="center", width=380, height=510)

title_label = tk.Label(card, text="To-Do List", font=title_font, fg="#4c5a71", bg="white")
title_label.pack(pady=(0, 15))

# ---- Entry row: text box + Add button ----
entry_row = tk.Frame(card, bg="white")
entry_row.pack(fill="x", pady=(0, 8))

task_entry = tk.Entry(
    entry_row, font=body_font, fg="#4c5a71", bg="#f7f9fc",
    relief="flat", insertbackground="#4c5a71"
)
task_entry.pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 8))
task_entry.bind("<Return>", add_task)
task_entry.focus()

add_button = tk.Button(
    entry_row, text="Add", font=("Segoe UI", 11, "bold"),
    bg="#3498db", fg="white", relief="flat", cursor="hand2",
    activebackground="#74b9ff", activeforeground="white",
    command=add_task, padx=14,
)
add_button.pack(side="right", ipady=6)

counter_label = tk.Label(card, text="", font=small_font, fg="#8a93a6", bg="white")
counter_label.pack(anchor="w", pady=(0, 8))

# ---- Scrollable task list area ----
list_container = tk.Frame(card, bg="white", highlightbackground="#e4e9f0", highlightthickness=1)
list_container.pack(fill="both", expand=True, pady=(0, 12))

task_canvas = tk.Canvas(list_container, bg="white", highlightthickness=0)
scrollbar = tk.Scrollbar(list_container, orient="vertical", command=task_canvas.yview)
task_list_frame = tk.Frame(task_canvas, bg="white")

task_list_frame.bind(
    "<Configure>",
    lambda e: task_canvas.configure(scrollregion=task_canvas.bbox("all"))
)
task_canvas.create_window((0, 0), window=task_list_frame, anchor="nw", width=330)
task_canvas.configure(yscrollcommand=scrollbar.set)

task_canvas.pack(side="left", fill="both", expand=True, padx=8, pady=8)
scrollbar.pack(side="right", fill="y")

task_canvas.bind_all("<MouseWheel>", on_mousewheel)
task_canvas.bind_all("<Button-4>", on_mousewheel)
task_canvas.bind_all("<Button-5>", on_mousewheel)

# ---- Clear completed button ----
clear_button = tk.Button(
    card, text="Clear Completed", font=("Segoe UI", 10),
    bg="#eef2f7", fg="#4c5a71", relief="flat", cursor="hand2",
    activebackground="#dbe4ee",
    command=clear_completed,
)
clear_button.pack(fill="x", ipady=6)

refresh_task_list()

if __name__ == "__main__":
    root.mainloop()