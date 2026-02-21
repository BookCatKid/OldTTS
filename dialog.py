import tkinter as tk
from tkinter import ttk


class Dialog:
    def __init__(self, parent, message, buttons, callback=None):
        self.parent = parent
        self.callback = callback
        self.result = None

        self.frame = tk.Frame(parent, bg="#2a2a2a",
                              highlightbackground="#666666", highlightthickness=1,
                              padx=20, pady=16)
        self.frame.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(self.frame, text=message, fg="#ffffff", bg="#2a2a2a",
                 font=("Segoe UI", 12, "bold")).pack(pady=(0, 12))

        btn_frame = tk.Frame(self.frame, bg="#2a2a2a")
        btn_frame.pack()

        for label in buttons:
            ttk.Button(btn_frame, text=label,
                       command=lambda l=label: self._on_click(l)).pack(side="left", padx=4)

    def _on_click(self, choice):
        self.result = choice
        self.frame.destroy()
        if self.callback:
            self.callback(choice)

    def close(self):
        self.frame.destroy()


def show_dialog(parent, message, buttons):
    result_holder = {"result": None}

    def callback(choice):
        result_holder["result"] = choice

    Dialog(parent, message, buttons, callback)
    return result_holder


def show_confirm(parent, message, on_confirm, on_cancel=None):
    def callback(choice):
        if choice == "Confirm":
            on_confirm()
        elif on_cancel:
            on_cancel()

    Dialog(parent, message, ["Confirm", "Cancel"], callback)
