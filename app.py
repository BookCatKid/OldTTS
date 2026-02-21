import tkinter as tk
from tkinter import ttk
import os
import sv_ttk
from utils import RECORDINGS_DIR, COLUMNS, is_recorded


def split_sentence():
    for widget in result_frame.winfo_children():
        widget.destroy()

    words = entry.get().split()
    for i, word in enumerate(words):
        row, col = divmod(i, COLUMNS)
        recorded = is_recorded(word)
        icon = "✔" if recorded else "✘"
        bg = "#1b5e20" if recorded else "#4a1c1c"
        border_color = "#4caf50" if recorded else "#f44336"
        icon_color = "#81c784" if recorded else "#ef9a9a"

        card = tk.Frame(result_frame, bg=bg, highlightbackground=border_color,
                        highlightthickness=1, padx=10, pady=6)
        card.grid(row=row, column=col, padx=6, pady=5, sticky="nsew")

        word_lbl = tk.Label(card, text=word, fg="#ffffff", bg=bg,
                            font=("Segoe UI", 11))
        word_lbl.pack(side="left")

        icon_lbl = tk.Label(card, text=icon, fg=icon_color, bg=bg,
                            font=("Segoe UI", 11))
        icon_lbl.pack(side="right", padx=(8, 0))

    for c in range(COLUMNS):
        result_frame.columnconfigure(c, weight=1)


root = tk.Tk()
root.title("Word Splitter")
root.geometry("600x600")

sv_ttk.set_theme("dark")

entry = ttk.Entry(root, font=("Segoe UI", 14))
entry.pack(fill="x", padx=20, pady=(20, 10))

submit_btn = ttk.Button(root, text="Submit", command=split_sentence)
submit_btn.pack(pady=(0, 10))

result_frame = ttk.Frame(root)
result_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

os.makedirs(RECORDINGS_DIR, exist_ok=True)

root.mainloop()
