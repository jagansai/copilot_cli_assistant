import tkinter as tk

from ui.theme import (
    ACCENT, BG_DARK, BG_PANEL, FG_DIM, FG_LIGHT, FG_QUESTION, FONT_MONO, FONT_UI_BOLD,
)


class OutputPanel(tk.Frame):
    """Scrollable read-only conversation history panel."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=BG_PANEL, bd=0, **kwargs)
        self.rowconfigure(1, weight=1)
        self.columnconfigure(0, weight=1)
        self._build()

    def _build(self):
        tk.Label(
            self,
            text="Conversation",
            anchor="w",
            font=FONT_UI_BOLD,
            bg=BG_PANEL,
            fg=FG_DIM,
        ).grid(row=0, column=0, sticky="w", padx=6, pady=(4, 0))

        scrollbar = tk.Scrollbar(self, bg=BG_PANEL, troughcolor=BG_DARK)
        scrollbar.grid(row=1, column=1, sticky="ns")

        self.text = tk.Text(
            self,
            wrap=tk.WORD,
            state=tk.DISABLED,
            yscrollcommand=scrollbar.set,
            font=FONT_MONO,
            bg=BG_DARK,
            fg=FG_LIGHT,
            insertbackground=FG_LIGHT,
            selectbackground=ACCENT,
            relief=tk.FLAT,
            padx=8,
            pady=6,
            bd=0,
        )
        self.text.grid(row=1, column=0, sticky="nsew")
        scrollbar.config(command=self.text.yview)

        self.text.tag_configure(
            "question", foreground=FG_QUESTION, font=("Consolas", 10, "bold")
        )
        self.text.tag_configure("divider", foreground="#444444")

    def append(self, query: str | None = None, answer: str | None = None):
        """Append a question header and/or a Copilot answer to the panel."""
        self.text.config(state=tk.NORMAL)

        if query is not None:
            if self.text.get("1.0", tk.END).strip():
                self.text.insert(tk.END, "\n")
            self.text.insert(tk.END, f"You:  {query}\n", "question")
            self.text.insert(tk.END, "\n")

        if answer is not None:
            self.text.insert(tk.END, answer + "\n")
            self.text.insert(tk.END, "─" * 60 + "\n", "divider")

        self.text.config(state=tk.DISABLED)
        self.text.see(tk.END)
