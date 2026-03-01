import tkinter as tk
from tkinter import filedialog, messagebox

from app import kb_store
from ui.theme import (
    ACCENT, ACCENT_HOVER, BG_DARK, BG_INPUT, BG_PANEL,
    FG_DIM, FG_LIGHT, FONT_UI, FONT_UI_BOLD,
)


class SettingsWindow(tk.Toplevel):
    """Modal settings dialog for managing the KB (commands.json) file."""

    def __init__(self, parent, on_kb_changed=None):
        super().__init__(parent)
        self.title("Settings — Knowledge Base")
        self.resizable(False, False)
        self.configure(bg=BG_DARK)
        self.transient(parent)
        self.grab_set()
        self._on_kb_changed = on_kb_changed
        self._build()
        self.wait_visibility()
        self.lift()

    # ------------------------------------------------------------------
    # Layout
    # ------------------------------------------------------------------

    def _build(self):
        tk.Label(
            self, text="Knowledge Base File", font=FONT_UI_BOLD,
            bg=BG_DARK, fg=FG_LIGHT,
        ).grid(row=0, column=0, columnspan=2, sticky="w", padx=16, pady=(14, 4))

        tk.Label(
            self, text="Location:", font=FONT_UI, bg=BG_DARK, fg=FG_DIM,
        ).grid(row=1, column=0, sticky="w", padx=(16, 4), pady=2)

        self._path_var = tk.StringVar(value=self._current_path_text())
        tk.Entry(
            self, textvariable=self._path_var, width=56,
            state="readonly", font=("Consolas", 9),
            bg=BG_INPUT, fg=FG_LIGHT, readonlybackground=BG_INPUT,
            relief=tk.FLAT, bd=2,
        ).grid(row=1, column=1, sticky="ew", padx=(0, 16), pady=2, ipady=3)

        sep = tk.Frame(self, bg=BG_PANEL, height=1)
        sep.grid(row=2, column=0, columnspan=2, sticky="ew", padx=16, pady=(10, 0))

        btn_frame = tk.Frame(self, bg=BG_DARK)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=(10, 16), padx=16)

        self._make_btn(btn_frame, "Browse / Replace…", self._browse).pack(side=tk.LEFT, padx=4)
        self._make_btn(btn_frame, "Delete KB", self._delete, danger=True).pack(side=tk.LEFT, padx=4)
        self._make_btn(btn_frame, "Close", self.destroy).pack(side=tk.LEFT, padx=4)

    def _make_btn(self, parent, text, cmd, danger=False):
        bg = "#c0392b" if danger else ACCENT
        hover = "#96281b" if danger else ACCENT_HOVER
        b = tk.Button(
            parent, text=text, command=cmd,
            font=FONT_UI, bg=bg, fg=FG_LIGHT,
            activebackground=hover, activeforeground=FG_LIGHT,
            relief=tk.FLAT, cursor="hand2", padx=10, pady=4,
        )
        b.bind("<Enter>", lambda _: b.config(bg=hover))
        b.bind("<Leave>", lambda _: b.config(bg=bg))
        return b

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _current_path_text(self):
        p = kb_store.kb_path()
        return str(p) if p.exists() else "(no KB file set)"

    def _browse(self):
        src = filedialog.askopenfilename(
            title="Select KB file",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            parent=self,
        )
        if not src:
            return
        kb_store.save_kb(src)
        self._path_var.set(str(kb_store.kb_path()))
        if self._on_kb_changed:
            self._on_kb_changed()

    def _delete(self):
        if not messagebox.askyesno(
            "Delete KB",
            "Remove the saved KB file?\n\nYou will be prompted to load one on next use.",
            parent=self,
        ):
            return
        kb_store.delete_kb()
        self._path_var.set("(no KB file set)")
        if self._on_kb_changed:
            self._on_kb_changed()
