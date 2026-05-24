#!/usr/bin/env python3
import subprocess
import tkinter as tk
from tkinter import Menu


class ClipboardSupport:
    """Enables clipboard operations on a widget, synced with compositor clipboard."""

    def __init__(self, widget) -> None:
        self.widget = widget
        self.popup_menu = Menu(self.widget, tearoff=0)
        self.popup_menu.add_command(label="Copy", command=self.copy)
        self.popup_menu.add_command(label="Cut", command=self.cut)
        self.popup_menu.add_command(label="Paste", command=self.paste)
        self.bind_right_click()

    def bind_right_click(self) -> None:
        self.widget.bind("<Button-3>", self.show_popup_menu)

    def show_popup_menu(self, event) -> None:
        self.widget.focus_set()
        self.popup_menu.post(event.x_root, event.y_root)

    def copy(self) -> None:
        """Copies the selected text to the system clipboard."""
        try:
            selected_text = self.widget.selection_get()
        except tk.TclError:
            return
        self.widget.clipboard_clear()
        self.widget.clipboard_append(selected_text)
        self._wl_copy(selected_text)

    def cut(self) -> None:
        try:
            selected_text = self.widget.selection_get()
        except tk.TclError:
            return
        self.widget.clipboard_clear()
        self.widget.clipboard_append(selected_text)
        self._wl_copy(selected_text)
        self.widget.delete("sel.first", "sel.last")

    def paste(self) -> None:
        text = self._wl_paste()
        self.widget.insert(tk.INSERT, text)

    @staticmethod
    def _wl_copy(text: str) -> None:
        """Write text to Wayland compositor clipboard via wl-copy."""
        try:
            subprocess.run(
                ["wl-copy"], input=text, text=True,
                timeout=2, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass

    @staticmethod
    def _wl_paste() -> str:
        """Read text from Wayland compositor clipboard via wl-paste."""
        try:
            result = subprocess.run(
                ["wl-paste", "-n"],
                capture_output=True, text=True, timeout=2,
            )
            return result.stdout
        except (FileNotFoundError, subprocess.TimeoutExpired):
            return ""
