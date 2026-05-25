#!/usr/bin/env python3
from tkinter import ttk
import tkinter as tk


class ProgressDialog(tk.Toplevel):
    """A progress dialog window with a label and a progress bar.

    Supports two modes:
      - "indeterminate" (default): animated bar, call start()/stop()
      - "determinate": call set_progress(0-100) to update percentage
    """

    def __init__(
        self,
        mode: str = "indeterminate",
        title: str = "Progress",
        label_text: str = "Please wait...",
    ) -> None:
        """
        Initialize the ProgressDialog.

        Args:
            mode: "indeterminate" for animated bar, "determinate" for percent bar.
            title: Window title.
            label_text: Text displayed above the progress bar.
        """
        super().__init__()
        self.title(title)
        self.attributes("-topmost", True)
        self.geometry("300x100")
        self.resizable(False, False)

        self.mode = mode

        # Create a label
        self.label = ttk.Label(self, text=label_text)
        self.label.pack(pady=10)

        # Create a progress bar
        if mode == "determinate":
            self.progress_bar = ttk.Progressbar(
                self,
                orient="horizontal",
                mode="determinate",
                length=200,
                maximum=100,
                value=0,
            )
        else:
            self.progress_bar = ttk.Progressbar(
                self,
                orient="horizontal",
                mode="indeterminate",
                length=200,
            )
        self.progress_bar.pack(pady=10)

        # Start the progress bar animation for indeterminate mode
        if mode == "indeterminate":
            self.start()

    def start(self) -> None:
        """Start the progress bar animation (indeterminate mode only)."""
        if self.mode == "indeterminate":
            self.progress_bar.start()

    def set_text(self, msg: str) -> None:
        """Update the label text."""
        self.label.configure(text=msg)

    def set_progress(self, percent: int) -> None:
        """Set determinate progress value (0-100)."""
        if self.mode == "determinate":
            self.progress_bar["value"] = percent

    def stop(self) -> None:
        """Stop the progress bar animation and destroy the dialog."""
        if self.mode == "indeterminate":
            self.progress_bar.stop()
        super().destroy()
