import tkinter as tk
from typing import Callable

from ui.theme import (
    ACCENT, ACCENT_HOVER, BG_INPUT, BG_PANEL, BG_DARK,
    FG_DIM, FG_LIGHT, FONT_MONO, FONT_UI_BOLD,
    INPUT_MIN_LINES, INPUT_MAX_LINES,
)


class InputPanel(tk.Frame):
    """Compact auto-expanding input bar with an inline submit button."""

    def __init__(self, parent, on_submit: Callable[[str], None], **kwargs):
        super().__init__(parent, bg=BG_PANEL, bd=0, **kwargs)
        self.columnconfigure(0, weight=1)
        self._on_submit_cb = on_submit
        self._build()

    def _build(self):
        tk.Label(
            self,
            text="Ask a question or paste a log message   "
                 "(Enter to submit · Shift+Enter for newline)",
            anchor="w",
            font=FONT_UI_BOLD,
            bg=BG_PANEL,
            fg=FG_DIM,
        ).grid(row=0, column=0, columnspan=2, sticky="w", padx=6, pady=(4, 0))

        self._scrollbar = tk.Scrollbar(self, bg=BG_PANEL, troughcolor=BG_DARK)
        self._scrollbar.grid(row=1, column=1, sticky="ns")
        self._scrollbar.grid_remove()

        self.text = tk.Text(
            self,
            wrap=tk.WORD,
            yscrollcommand=self._scrollbar_set,
            font=FONT_MONO,
            bg=BG_INPUT,
            fg=FG_LIGHT,
            insertbackground=FG_LIGHT,
            selectbackground=ACCENT,
            relief=tk.FLAT,
            padx=8,
            pady=6,
            bd=0,
            height=INPUT_MIN_LINES,
        )
        self.text.grid(row=1, column=0, sticky="ew")
        self._scrollbar.config(command=self.text.yview)

        self.submit_btn = tk.Button(
            self,
            text="Ask Copilot",
            command=self._submit,
            font=FONT_UI_BOLD,
            bg=ACCENT,
            fg="white",
            activebackground=ACCENT_HOVER,
            activeforeground="white",
            relief=tk.FLAT,
            padx=12,
            pady=6,
            cursor="hand2",
            bd=0,
        )
        self.submit_btn.grid(row=1, column=2, sticky="s", padx=(6, 6), pady=(0, 4))

        self.text.bind("<Return>", self._on_enter)
        self.text.bind("<Control-Return>", lambda _e: self._submit())
        self.text.bind("<<Modified>>", self._resize)

    # ------------------------------------------------------------------
    # Internal handlers
    # ------------------------------------------------------------------

    def _scrollbar_set(self, first: float, last: float):
        if float(first) <= 0.0 and float(last) >= 1.0:
            self._scrollbar.grid_remove()
        else:
            self._scrollbar.grid()
        self._scrollbar.set(first, last)

    def _on_enter(self, event=None):
        """Enter submits; Shift+Enter inserts a newline."""
        if event and event.state & 0x1:
            return None
        self._submit()
        return "break"

    def _resize(self, _event=None):
        nlines = int(self.text.index(tk.END).split(".")[0]) - 1
        new_height = max(INPUT_MIN_LINES, min(nlines, INPUT_MAX_LINES))
        if int(self.text.cget("height")) != new_height:
            self.text.config(height=new_height)
        self.text.edit_modified(False)

    def _submit(self):
        query = self.text.get("1.0", tk.END).strip()
        if not query:
            return
        self.text.delete("1.0", tk.END)
        self.text.edit_modified(False)
        self.text.config(height=INPUT_MIN_LINES)
        self._on_submit_cb(query)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def set_busy(self, busy: bool):
        """Disable/enable the input and button during a Copilot call."""
        self.submit_btn.config(
            state=tk.DISABLED if busy else tk.NORMAL,
            text="Thinking…" if busy else "Ask Copilot",
        )
        if not busy:
            self.text.focus_set()
