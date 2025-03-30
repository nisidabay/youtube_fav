#!/usr/bin/env python3
from tkinter import ttk
import tkinter as tk


class ProgressDialog(tk.Toplevel):
    """A progress dialog window with a label and a progress bar."""

    def __init__(self) -> None:
        """
        Initialize the ProgressDialog.

        """
        super().__init__()
        self.title("Progress Dialog")
        self.attributes("-topmost", True)
        self.geometry("300x100")
        self.resizable(False, False)

        # Create a label
        self.label = ttk.Label(self, text="Validating links. Please wait ...")
        self.label.pack(pady=10)

        # Create a progress bar
        self.progress_bar = ttk.Progressbar(
            self,
            orient="horizontal",
            mode="indeterminate",
            length=200,
        )
        self.progress_bar.pack(pady=10)

        # Start the progress bar animation
        self.start()

    def start(self) -> None:
        """
        Start the progress bar animation.
        """
        self.progress_bar.start()

    def stop(self) -> None:
        """
        Stop the progress bar animation.
        """
        self.progress_bar.stop()
        super().destroy()
