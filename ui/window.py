import os
import tempfile
import threading
import tkinter as tk
from tkinter import filedialog, messagebox

from app import kb_store
from app.copilot_runner import run_copilot
from app.prompt_builder import build_prompt
from app.sanitizer import clean_output
from ui.controls_row import ControlsRow
from ui.settings_window import SettingsWindow
from ui.input_panel import InputPanel
from ui.output_panel import OutputPanel
from ui.status_bar import StatusBar
from ui.theme import BG_DARK


class CopilotApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Copilot CLI Assistant")
        self.geometry("960x680")
        self.minsize(640, 400)
        self.configure(bg=BG_DARK)

        fd, self._history_path = tempfile.mkstemp(
            prefix="copilot_history_", suffix=".txt"
        )
        os.close(fd)

        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.after(200, self._check_kb)

    # ------------------------------------------------------------------
    # Layout
    # ------------------------------------------------------------------

    def _build_ui(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)   # output panel expands
        self.rowconfigure(1, weight=0)   # status bar
        self.rowconfigure(2, weight=0)   # controls row
        self.rowconfigure(3, weight=0)   # input panel

        self._output = OutputPanel(self)
        self._output.grid(row=0, column=0, sticky="nsew", padx=10, pady=(10, 4))

        self._status = StatusBar(self)
        self._status.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 1))

        self._controls = ControlsRow(self, on_settings=self._open_settings)
        self._controls.grid(row=2, column=0, sticky="ew", padx=10, pady=(0, 2))

        self._input = InputPanel(self, on_submit=self._on_submit)
        self._input.grid(row=3, column=0, sticky="ew", padx=10, pady=(2, 10))

    # ------------------------------------------------------------------
    # Application logic
    # ------------------------------------------------------------------

    def _on_submit(self, query: str):
        use_dir, path = self._controls.get_dir()
        prompt = build_prompt(query, use_dir, path)
        dirs = [path] if use_dir and path else []

        self._output.append(query=query)
        self._input.set_busy(True)
        self._status.start()

        threading.Thread(
            target=self._run_in_background,
            args=(prompt, dirs, query),
            daemon=True,
        ).start()

    def _run_in_background(self, prompt: str, dirs: list, query: str):
        raw = run_copilot(prompt, dirs)
        answer = clean_output(raw)
        with open(self._history_path, "a", encoding="utf-8") as fh:
            fh.write(f"YOU: {query}\n{answer}\n" + "─" * 60 + "\n\n")
        self.after(0, lambda: self._on_response(answer))

    def _on_response(self, answer: str):
        self._status.stop()
        self._output.append(answer=answer)
        self._input.set_busy(False)

    def _check_kb(self):
        if kb_store.kb_exists():
            return
        messagebox.showinfo(
            "Knowledge Base Required",
            "No knowledge base file found.\n\nPlease select a JSON KB file to load into Copilot CLI Assistant.",
            parent=self,
        )
        src = filedialog.askopenfilename(
            title="Select KB file",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            parent=self,
        )
        if src:
            kb_store.save_kb(src)
            self._controls.refresh_path()
        else:
            messagebox.showwarning(
                "No KB Loaded",
                "No KB file was selected. You can load one at any time via ⚙ Settings.",
                parent=self,
            )

    def _open_settings(self):
        SettingsWindow(self, on_kb_changed=self._controls.refresh_path)

    def _on_close(self):
        try:
            os.remove(self._history_path)
        except OSError:
            pass
        self.destroy()
