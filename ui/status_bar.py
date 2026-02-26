import tkinter as tk

from ui.theme import BG_DARK, FG_SPINNER, FONT_UI, SPINNER_FRAMES


class StatusBar(tk.Label):
    """Thin label that animates a spinner while Copilot is processing."""

    def __init__(self, parent, **kwargs):
        super().__init__(
            parent,
            text="",
            anchor="w",
            font=FONT_UI,
            bg=BG_DARK,
            fg=FG_SPINNER,
            **kwargs,
        )
        self._job = None
        self._idx = 0

    def start(self):
        self._idx = 0
        self._tick()

    def _tick(self):
        self.config(text=SPINNER_FRAMES[self._idx])
        self._idx = (self._idx + 1) % len(SPINNER_FRAMES)
        self._job = self.after(350, self._tick)

    def stop(self):
        if self._job:
            self.after_cancel(self._job)
            self._job = None
        self.config(text="")
