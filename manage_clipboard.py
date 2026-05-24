#!/usr/bin/env python3
import tkinter as tk
from tkinter import Menu


class ClipboardSupport:
    """Enables clipboard operations on a widget"""

    def __init__(self, widget) -> None:
        """
        Initializes the ClipboardSupport object.

        Args:
            widget: The widget to enable clipboard support on.
        """
        self.widget = widget
        # -- Create the popup menu and binds it to the widget
        self.popup_menu = Menu(self.widget, tearoff=0)
        self.popup_menu.add_command(label="Copy", command=self.copy)
        self.popup_menu.add_command(label="Cut", command=self.cut)
        self.popup_menu.add_command(label="Paste", command=self.paste)
        # -- Bind the right button to trigger the popup menu
        self.bind_right_click()
        # -- Bind keyboard shortcuts (system clipboard)
        self.widget.bind("<Control-c>", lambda e: self.copy())
        self.widget.bind("<Control-x>", lambda e: self.cut())
        self.widget.bind("<Control-v>", lambda e: self.paste())

    def bind_right_click(self) -> None:
        """Binds the right-click event to the widget."""
        self.widget.bind("<Button-3>", self.show_popup_menu)

    def show_popup_menu(self, event) -> None:
        """
        Displays the popup menu when right-click on the widget.

        Args:
            event: The event object containing information about the event.
        """
        self.widget.focus_set()
        self.popup_menu.post(event.x_root, event.y_root)

    def copy(self) -> None:
        """Copies the selected text to the clipboard."""
        try:
            selected_text = self.widget.selection_get()
        except tk.TclError:
            return  # No text selected, silently ignore
        self.widget.clipboard_clear(selection="CLIPBOARD")
        self.widget.clipboard_append(selected_text, selection="CLIPBOARD")

    def cut(self) -> None:
        """Cuts the selected text and copies it to the clipboard."""
        try:
            selected_text = self.widget.selection_get()
        except tk.TclError:
            return  # No text selected, silently ignore
        self.widget.clipboard_clear(selection="CLIPBOARD")
        self.widget.clipboard_append(selected_text, selection="CLIPBOARD")
        self.widget.delete("sel.first", "sel.last")

    def paste(self) -> None:
        """Pastes the clipboard content at the cursor position in the widget."""
        try:
            clipboard_text = self.widget.clipboard_get(selection="CLIPBOARD")
        except tk.TclError:
            return  # Clipboard empty, silently ignore
        self.widget.insert(tk.INSERT, clipboard_text)
