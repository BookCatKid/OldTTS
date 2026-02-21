import tkinter as tk
from tkinter import ttk
import os
import sv_ttk
from utils import RECORDINGS_DIR, COLUMNS, is_recorded


def build_splitter_tab(parent):
    frame = ttk.Frame(parent)

    entry = ttk.Entry(frame, font=("Segoe UI", 14))
    entry.pack(fill="x", padx=20, pady=(20, 10))

    result_frame = ttk.Frame(frame)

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

    submit_btn = ttk.Button(frame, text="Submit", command=split_sentence)
    submit_btn.pack(pady=(0, 10))

    result_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    return frame


def build_recordings_tab(parent):
    frame = ttk.Frame(parent)

    listbox_frame = ttk.Frame(frame)
    listbox_frame.pack(fill="both", expand=True, padx=20, pady=20)

    scrollbar = ttk.Scrollbar(listbox_frame)
    scrollbar.pack(side="right", fill="y")

    listbox = tk.Listbox(listbox_frame, font=("Segoe UI", 11),
                         yscrollcommand=scrollbar.set)
    listbox.pack(side="left", fill="both", expand=True)
    scrollbar.config(command=listbox.yview)

    def refresh():
        listbox.delete(0, tk.END)
        if os.path.isdir(RECORDINGS_DIR):
            files = sorted(os.listdir(RECORDINGS_DIR))
            for f in files:
                if f.lower().endswith((".wav", ".mp3", ".flac", ".ogg")):
                    listbox.insert(tk.END, f)
        if listbox.size() == 0:
            listbox.insert(tk.END, "(no recordings found)")

    ttk.Button(frame, text="Refresh", command=refresh).pack(pady=(0, 10))
    refresh()

    return frame


def build_stats_tab(parent):
    frame = ttk.Frame(parent)

    info_frame = ttk.Frame(frame)
    info_frame.pack(fill="both", expand=True, padx=20, pady=20)

    def refresh():
        for widget in info_frame.winfo_children():
            widget.destroy()

        count = 0
        total_size = 0
        if os.path.isdir(RECORDINGS_DIR):
            for f in os.listdir(RECORDINGS_DIR):
                if f.lower().endswith((".wav", ".mp3", ".flac", ".ogg")):
                    count += 1
                    total_size += os.path.getsize(os.path.join(RECORDINGS_DIR, f))

        if total_size < 1024:
            size_str = f"{total_size} B"
        elif total_size < 1024 * 1024:
            size_str = f"{total_size / 1024:.1f} KB"
        else:
            size_str = f"{total_size / (1024 * 1024):.1f} MB"

        stats = [
            ("Total recordings", str(count)),
            ("Total size", size_str),
            ("Recordings folder", RECORDINGS_DIR),
        ]

        for i, (label, value) in enumerate(stats):
            ttk.Label(info_frame, text=label, font=("Segoe UI", 11, "bold")).grid(
                row=i, column=0, sticky="w", pady=6, padx=(0, 20))
            ttk.Label(info_frame, text=value, font=("Segoe UI", 11)).grid(
                row=i, column=1, sticky="w", pady=6)

    ttk.Button(frame, text="Refresh", command=refresh).pack(pady=(20, 10))
    refresh()

    return frame


root = tk.Tk()
root.title("Word Splitter")
root.geometry("600x600")

sv_ttk.set_theme("dark")

notebook = ttk.Notebook(root)
notebook.pack(fill="both", expand=True, padx=10, pady=10)

notebook.add(build_splitter_tab(notebook), text="  Splitter  ")
notebook.add(build_recordings_tab(notebook), text="  Recordings  ")
notebook.add(build_stats_tab(notebook), text="  Stats  ")

os.makedirs(RECORDINGS_DIR, exist_ok=True)

root.mainloop()
