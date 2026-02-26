import tkinter as tk
from pathlib import Path

from ui.theme import BG_DARK, BG_PANEL, FG_DIM, FG_LIGHT, FONT_UI


class ControlsRow(tk.Frame):
    """Checkbox + path entry for the optional --add-dir flag."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=BG_DARK, **kwargs)
        self.columnconfigure(1, weight=1)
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

        default_path = str(Path("data/commands.json").resolve())
        self.path_var = tk.StringVar(value=default_path)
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

    def _toggle(self):
        if self.use_dir_var.get():
            self._path_entry.config(state=tk.NORMAL, fg=FG_LIGHT)
        else:
            self._path_entry.config(state=tk.DISABLED, fg=FG_DIM)

    def get_dir(self) -> tuple[bool, str]:
        """Return (use_dir, path) for the current checkbox/entry state."""
        return self.use_dir_var.get(), self.path_var.get().strip()
