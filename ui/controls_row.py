import tkinter as tk
from typing import Callable, Optional

from app import kb_store
from ui.theme import ACCENT, ACCENT_HOVER, BG_DARK, BG_PANEL, FG_DIM, FG_LIGHT, FONT_UI


class ControlsRow(tk.Frame):
    """Checkbox + path entry + settings button for the optional --add-dir flag."""

    def __init__(self, parent, on_settings: Optional[Callable] = None, **kwargs):
        super().__init__(parent, bg=BG_DARK, **kwargs)
        self.columnconfigure(1, weight=1)
        self._on_settings = on_settings
        self._build()

    def _build(self):
        self.use_dir_var = tk.BooleanVar(value=False)
        tk.Checkbutton(
            self,
            text="Include path  →",
            variable=self.use_dir_var,
            command=self._toggle,
            font=FONT_UI,
            bg=BG_DARK,
            fg=FG_LIGHT,
            activebackground=BG_DARK,
            activeforeground=FG_LIGHT,
            selectcolor=BG_PANEL,
            cursor="hand2",
        ).grid(row=0, column=0, padx=(0, 6))

        self.path_var = tk.StringVar(value=str(kb_store.kb_path()))
        self._path_entry = tk.Entry(
            self,
            textvariable=self.path_var,
            font=("Consolas", 9),
            state=tk.DISABLED,
            bg=BG_PANEL,
            fg=FG_DIM,
            disabledbackground=BG_PANEL,
            disabledforeground=FG_DIM,
            insertbackground=FG_LIGHT,
            relief=tk.FLAT,
            bd=2,
        )
        self._path_entry.grid(row=0, column=1, sticky="ew", ipady=3)

        settings_btn = tk.Button(
            self,
            text="⚙ Settings",
            command=self._on_settings,
            font=FONT_UI,
            bg=ACCENT,
            fg=FG_LIGHT,
            activebackground=ACCENT_HOVER,
            activeforeground=FG_LIGHT,
            relief=tk.FLAT,
            cursor="hand2",
            padx=8,
            pady=2,
        )
        settings_btn.grid(row=0, column=2, padx=(8, 0))
        settings_btn.bind("<Enter>", lambda _: settings_btn.config(bg=ACCENT_HOVER))
        settings_btn.bind("<Leave>", lambda _: settings_btn.config(bg=ACCENT))

    def _toggle(self):
        if self.use_dir_var.get():
            self._path_entry.config(state=tk.NORMAL, fg=FG_LIGHT)
        else:
            self._path_entry.config(state=tk.DISABLED, fg=FG_DIM)

    def refresh_path(self):
        """Sync the path entry with the current AppData KB location."""
        self.path_var.set(str(kb_store.kb_path()))

    def get_dir(self) -> tuple[bool, str]:
        """Return (use_dir, path) for the current checkbox/entry state."""
        return self.use_dir_var.get(), self.path_var.get().strip()
