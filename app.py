import tkinter as tk
from tkinter import ttk
import os
import sounddevice as sd
import sv_ttk
from utils import (
    RECORDINGS_DIR, COLUMNS, SAMPLE_RATE,
    is_recorded, list_recordings, list_backups, get_recording_stats,
    backup_recording, save_recording, delete_recording, delete_backup,
    restore_backup, backup_recording_by_filename,
)
from generate_sentence import generate_sentence
from dialog import Dialog, show_confirm
from pydub import AudioSegment


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Bad TTS Recorder")
        self.root.geometry("700x700")

        sv_ttk.set_theme("dark")
        os.makedirs(RECORDINGS_DIR, exist_ok=True)

        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        self.build_splitter_tab()
        self.build_recorder_tab()
        self.build_recordings_tab()
        self.build_stats_tab()

    def build_splitter_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="  Splitter  ")

        self.splitter_entry = ttk.Entry(frame, font=("Segoe UI", 14))
        self.splitter_entry.pack(fill="x", padx=20, pady=(20, 10))

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(pady=(0, 10))

        ttk.Button(btn_frame, text="Submit", command=self.split_sentence).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Record All ▶", command=self.send_to_recorder).pack(side="left", padx=4)

        self.result_frame = ttk.Frame(frame)
        self.result_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        ttk.Button(frame, text="Generate Sentence 🎉", command=self.generate_sentence).pack(pady=(0, 20))

    def generate_sentence(self):
        words = self.splitter_entry.get().split()
        for word in words:
            if not is_recorded(word):
                Dialog(self.notebook, f'Cannot generate sentence. "{word}" is not recorded.',
                        ["OK"])
                return
        generate_sentence(words)

    def split_sentence(self):
        for widget in self.result_frame.winfo_children():
            widget.destroy()

        words = self.splitter_entry.get().split()
        for i, word in enumerate(words):
            row, col = divmod(i, COLUMNS)
            recorded = is_recorded(word)
            icon = "✔" if recorded else "✘"
            bg = "#1b5e20" if recorded else "#4a1c1c"
            border_color = "#4caf50" if recorded else "#f44336"
            icon_color = "#81c784" if recorded else "#ef9a9a"

            card = tk.Frame(self.result_frame, bg=bg, highlightbackground=border_color,
                            highlightthickness=1, padx=10, pady=6)
            card.grid(row=row, column=col, padx=6, pady=5, sticky="nsew")

            tk.Label(card, text=word, fg="#ffffff", bg=bg,
                     font=("Segoe UI", 11)).pack(side="left")
            tk.Label(card, text=icon, fg=icon_color, bg=bg,
                     font=("Segoe UI", 11)).pack(side="right", padx=(8, 0))

        for c in range(COLUMNS):
            self.result_frame.columnconfigure(c, weight=1)

    def send_to_recorder(self):
        sentence = self.splitter_entry.get().strip()
        if not sentence:
            return
        words = sentence.split()
        unrecorded = [w for w in words if not is_recorded(w)]
        if not unrecorded:
            unrecorded = words
        self.recorder_queue = list(dict.fromkeys(unrecorded))
        self.recorder_queue_index = 0
        self.load_recorder_word()
        self.notebook.select(self.recorder_frame)

    def build_recorder_tab(self):
        self.recorder_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.recorder_frame, text="  Recorder  ")

        self.recorder_queue = []
        self.recorder_queue_index = 0
        self.is_recording = False
        self.recorded_audio = None

        self.word_display = ttk.Label(self.recorder_frame, text="No word loaded",
                                      font=("Segoe UI", 24, "bold"))
        self.word_display.pack(pady=(40, 5))

        self.queue_label = ttk.Label(self.recorder_frame, text="",
                                     font=("Segoe UI", 10))
        self.queue_label.pack(pady=(0, 20))

        manual_frame = ttk.Frame(self.recorder_frame)
        manual_frame.pack(pady=(0, 20))
        ttk.Label(manual_frame, text="Word:", font=("Segoe UI", 11)).pack(side="left", padx=(0, 6))
        self.recorder_word_entry = ttk.Entry(manual_frame, font=("Segoe UI", 12), width=20)
        self.recorder_word_entry.pack(side="left", padx=(0, 6))
        ttk.Button(manual_frame, text="Add to Queue", command=self.load_manual_word).pack(side="left")

        self.record_btn = ttk.Button(self.recorder_frame, text="⏺  Record",
                                     command=self.toggle_recording)
        self.record_btn.pack(pady=(0, 10))

        self.play_btn = ttk.Button(self.recorder_frame, text="▶  Play",
                                   command=self.play_recording)
        self.play_btn.pack(pady=(0, 10))

        self.recorder_status = ttk.Label(self.recorder_frame, text="", font=("Segoe UI", 10))
        self.recorder_status.pack(pady=(0, 10))

        nav_frame = ttk.Frame(self.recorder_frame)
        nav_frame.pack(pady=(10, 0))
        ttk.Button(nav_frame, text="◀ Prev", command=self.prev_word).pack(side="left", padx=6)
        ttk.Button(nav_frame, text="Next ▶", command=self.next_word).pack(side="left", padx=6)

    def load_manual_word(self):
        word = self.recorder_word_entry.get().strip()
        if word:
            self.recorder_queue.append(word)
            self.recorder_queue_index = len(self.recorder_queue) - 1
            self.load_recorder_word()

    def load_recorder_word(self):
        if not self.recorder_queue:
            self.word_display.config(text="No word loaded")
            self.queue_label.config(text="")
            return
        idx = self.recorder_queue_index
        word = self.recorder_queue[idx]
        self.word_display.config(text=word)
        self.queue_label.config(text=f"Word {idx + 1} of {len(self.recorder_queue)}")
        status = "✔ Already recorded" if is_recorded(word) else "Not yet recorded"
        self.recorder_status.config(text=status)

    def play_recording(self):
        if not self.recorder_queue:
            return
        word = self.recorder_queue[self.recorder_queue_index]
        if not is_recorded(word):
            self.recorder_status.config(text="Word not recorded yet.")
            return
        path = os.path.join(RECORDINGS_DIR, f"{word.lower()}.wav")
        audio = AudioSegment.from_wav(path)
        sd.play(audio.get_array_of_samples(), samplerate=audio.frame_rate)
        self.recorder_status.config(text=f"Playing: {word}.wav")

    def toggle_recording(self):
        if self.is_recording:
            self.stop_recording()
        else:
            self.start_recording()

    def start_recording(self):
        if not self.recorder_queue:
            return
        self.is_recording = True
        self.record_btn.config(text="⏹  Stop & Save")
        self.recorder_status.config(text="🔴 Recording...")
        self.recorded_audio = []

        def callback(indata, frames, time_info, status):
            self.recorded_audio.append(indata.copy())

        self.stream = sd.InputStream(samplerate=SAMPLE_RATE, channels=1, callback=callback)
        self.stream.start()

    def stop_recording(self):
        self.is_recording = False
        self.stream.stop()
        self.stream.close()
        self.record_btn.config(text="⏺  Record")

        if self.recorded_audio:
            import numpy as np
            audio = np.concatenate(self.recorded_audio, axis=0)
            word = self.recorder_queue[self.recorder_queue_index].lower()

            if is_recorded(word):
                self._pending_audio = audio
                self._pending_word = word
                Dialog(self.recorder_frame, f'"{word}.wav" already exists',
                       ["Backup & Save", "Overwrite", "Discard"],
                       callback=lambda c: self._resolve_overwrite(c))
                return

            save_recording(word, audio)
            self.recorder_status.config(text=f"✔ Saved: {word}.wav")

            if self.recorder_queue_index < len(self.recorder_queue) - 1:
                self.root.after(800, self.next_word)

    def _resolve_overwrite(self, choice):
        if choice == "discard":
            self.recorder_status.config(text="Discarded new recording")
            return

        if choice == "backup":
            backup_recording(self._pending_word)

        save_recording(self._pending_word, self._pending_audio)
        label = "✔ Backed up & saved" if choice == "backup" else "✔ Overwritten"
        self.recorder_status.config(text=f"{label}: {self._pending_word}.wav")

        if self.recorder_queue_index < len(self.recorder_queue) - 1:
            self.root.after(800, self.next_word)

    def next_word(self):
        if self.recorder_queue_index < len(self.recorder_queue) - 1:
            self.recorder_queue_index += 1
            self.load_recorder_word()

    def prev_word(self):
        if self.recorder_queue_index > 0:
            self.recorder_queue_index -= 1
            self.load_recorder_word()

    def build_recordings_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="  Recordings  ")

        pane = ttk.PanedWindow(frame, orient="vertical")
        pane.pack(fill="both", expand=True, padx=20, pady=(10, 0))

        rec_panel = ttk.Frame(pane)
        pane.add(rec_panel, weight=1)

        ttk.Label(rec_panel, text="Recordings", font=("Segoe UI", 12, "bold")).pack(anchor="w")

        rec_lb_frame = ttk.Frame(rec_panel)
        rec_lb_frame.pack(fill="both", expand=True, pady=(4, 0))
        rec_scroll = ttk.Scrollbar(rec_lb_frame)
        rec_scroll.pack(side="right", fill="y")
        self.rec_listbox = tk.Listbox(rec_lb_frame, font=("Segoe UI", 11),
                                      yscrollcommand=rec_scroll.set)
        self.rec_listbox.pack(side="left", fill="both", expand=True)
        rec_scroll.config(command=self.rec_listbox.yview)
        self.rec_listbox.bind("<Button-3>", lambda e: self.show_rec_context_menu(e))

        bak_panel = ttk.Frame(pane)
        pane.add(bak_panel, weight=1)

        ttk.Label(bak_panel, text="Backups", font=("Segoe UI", 12, "bold")).pack(anchor="w")

        bak_lb_frame = ttk.Frame(bak_panel)
        bak_lb_frame.pack(fill="both", expand=True, pady=(4, 0))
        bak_scroll = ttk.Scrollbar(bak_lb_frame)
        bak_scroll.pack(side="right", fill="y")
        self.bak_listbox = tk.Listbox(bak_lb_frame, font=("Segoe UI", 11),
                                      yscrollcommand=bak_scroll.set)
        self.bak_listbox.pack(side="left", fill="both", expand=True)
        bak_scroll.config(command=self.bak_listbox.yview)
        self.bak_listbox.bind("<Button-3>", lambda e: self.show_bak_context_menu(e))

        ttk.Button(frame, text="Refresh", command=self.refresh_recordings).pack(pady=10)
        self.refresh_recordings()

    def refresh_recordings(self):
        self.rec_listbox.delete(0, tk.END)
        files = list_recordings()
        for f in files:
            self.rec_listbox.insert(tk.END, f)
        if not files:
            self.rec_listbox.insert(tk.END, "(no recordings found)")

        self.bak_listbox.delete(0, tk.END)
        backups = list_backups()
        for f in backups:
            self.bak_listbox.insert(tk.END, f)
        if not backups:
            self.bak_listbox.insert(tk.END, "(no backups found)")

    def show_rec_context_menu(self, event):
        selection = self.rec_listbox.curselection()
        if not selection:
            self.rec_listbox.selection_set(self.rec_listbox.nearest(event.y))
            selection = self.rec_listbox.curselection()
        if not selection:
            return
        filename = self.rec_listbox.get(selection[0])
        if filename == "(no recordings found)":
            return

        menu = tk.Menu(self.root, tearoff=0)
        menu.add_command(label="Backup", command=lambda: self.do_backup_recording(filename))
        menu.add_command(label="Delete", command=lambda: self.do_delete_recording(filename))
        menu.add_separator()
        menu.add_command(label="Refresh", command=self.refresh_recordings)
        menu.tk_popup(event.x_root, event.y_root)

    def show_bak_context_menu(self, event):
        selection = self.bak_listbox.curselection()
        if not selection:
            self.bak_listbox.selection_set(self.bak_listbox.nearest(event.y))
            selection = self.bak_listbox.curselection()
        if not selection:
            return
        filename = self.bak_listbox.get(selection[0])
        if filename == "(no backups found)":
            return

        menu = tk.Menu(self.root, tearoff=0)
        menu.add_command(label="Restore", command=lambda: self.do_restore_backup(filename))
        menu.add_command(label="Delete", command=lambda: self.do_delete_backup(filename))
        menu.add_separator()
        menu.add_command(label="Refresh", command=self.refresh_recordings)
        menu.tk_popup(event.x_root, event.y_root)

    def do_backup_recording(self, filename):
        result = backup_recording_by_filename(filename)
        if result:
            self.refresh_recordings()

    def do_delete_recording(self, filename):
        show_confirm(self.notebook, f"Delete recording '{filename}'?",
                     lambda: self._confirm_delete_recording(filename))

    def _confirm_delete_recording(self, filename):
        delete_recording(filename)
        self.refresh_recordings()

    def do_restore_backup(self, filename):
        restore_backup(filename)
        self.refresh_recordings()

    def do_delete_backup(self, filename):
        show_confirm(self.notebook, f"Delete backup '{filename}'?",
                     lambda: self._confirm_delete_backup(filename))

    def _confirm_delete_backup(self, filename):
        delete_backup(filename)
        self.refresh_recordings()

    def build_stats_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="  Stats  ")

        self.stats_frame = ttk.Frame(frame)
        self.stats_frame.pack(fill="both", expand=True, padx=20, pady=20)

        ttk.Button(frame, text="Refresh", command=self.refresh_stats).pack(pady=(0, 10))
        self.refresh_stats()

    def refresh_stats(self):
        for widget in self.stats_frame.winfo_children():
            widget.destroy()

        count, size_str = get_recording_stats()

        stats = [
            ("Total recordings", str(count)),
            ("Total size", size_str),
            ("Recordings folder", RECORDINGS_DIR),
        ]

        for i, (label, value) in enumerate(stats):
            ttk.Label(self.stats_frame, text=label, font=("Segoe UI", 11, "bold")).grid(
                row=i, column=0, sticky="w", pady=6, padx=(0, 20))
            ttk.Label(self.stats_frame, text=value, font=("Segoe UI", 11)).grid(
                row=i, column=1, sticky="w", pady=6)


root = tk.Tk()
App(root)
root.mainloop()
