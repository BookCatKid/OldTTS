import tkinter as tk
from tkinter import ttk
import sv_ttk


def split_sentence():
    for widget in result_frame.winfo_children():
        widget.destroy()

    words = entry.get().split()
    for word in words:
        lbl = ttk.Label(result_frame, text=word, font=("Segoe UI", 12))
        lbl.pack(anchor="w", pady=2)


root = tk.Tk()
root.title("Word Splitter")
root.geometry("400x400")

sv_ttk.set_theme("dark")

entry = ttk.Entry(root, font=("Segoe UI", 14))
entry.pack(fill="x", padx=20, pady=(20, 10))

submit_btn = ttk.Button(root, text="Submit", command=split_sentence)
submit_btn.pack(pady=(0, 10))

result_frame = ttk.Frame(root)
result_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

root.mainloop()
