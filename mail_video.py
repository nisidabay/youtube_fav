#!/usr/bin/env python3

import subprocess
import threading
import tkinter as tk
from tkinter import messagebox

import ttkbootstrap as ttk  # type: ignore

from create_widgets import LabelCreator, ScrolledtextCreator, ButtonCreator
from manage_clipboard import ClipboardSupport


class MailVideo:

    """Mail video link."""

    def __init__(self, master, video_link: str):
        """
        Initializes a new instance of the MailVideo class.

        Args:
            master: The parent window.
            video_link (str): The YouTube link of the video to mail.
        """
        self.master = master
        self.video_link = video_link

        # -- Toplevel
        self.mail_window = tk.Toplevel(self.master)
        self.mail_window.attributes("-topmost", True)
        self.mail_window.transient()
        self.mail_window.title("Mail video")
        self.mail_window.geometry("500x300")
        self.mail_window.resizable(False, False)

        # -- Label
        LabelCreator(
            self.mail_window, text="MAIL LINK", font=("Arial 12"), anchor=tk.CENTER
        ).grid(
            row=0,
            column=1,
            padx=10,
            pady=5,
            sticky="ew",
            columnspan=2,
        )

        LabelCreator(self.mail_window, text="Email address:").grid(
            row=1, column=0, padx=10, pady=5, sticky="w"
        )
        LabelCreator(self.mail_window, text="Subject:").grid(
            row=2, column=0, padx=10, pady=5, sticky="w"
        )

        LabelCreator(self.mail_window, text="Text:").grid(
            row=3, column=0, padx=10, pady=15, sticky="w"
        )

        # -- Entry
        self.email_entry = ttk.Entry(self.mail_window, width=40)
        self.email_entry.grid(row=1, column=1, columnspan=2, padx=10, pady=5)
        self.email_entry.focus_set()

        # -- enable ClipboardSupport
        ClipboardSupport(self.email_entry)

        # -- Entry
        self.subject_entry = ttk.Entry(self.mail_window, width=40)
        self.subject_entry.grid(row=2, column=1, columnspan=2, padx=10, pady=5)

        # -- enable ClipboardSupport
        ClipboardSupport(self.subject_entry)

        # -- ScrolledText
        self.text_entry = ScrolledtextCreator(self.mail_window, width=38, height=5)
        self.text_entry.grid(row=3, column=1, columnspan=2, padx=10, pady=15)

        # -- enable ClipboardSupport
        ClipboardSupport(self.text_entry)

        # -- Button
        ButtonCreator(
            self.mail_window,
            text="Send",
            command=self.send_email,
        ).grid(row=4, column=1, padx=10, pady=5, sticky="w")

        ButtonCreator(
            self.mail_window,
            text="Cancel",
            command=self.on_mail_window_close,
        ).grid(row=4, column=2, padx=10, pady=5, sticky="e")

        self.master.wait_window(self.mail_window)

    def send_email(self) -> None:
        """Sends the email with the video link thru a bash script."""

        # Retrieve the subject and email address from the entries in the Toplevel window
        subject = self.subject_entry.get()
        mail = self.email_entry.get()
        text = self.text_entry.get("1.0", tk.END)

        if not subject or not mail:
            messagebox.showwarning(
                title="Missing data", message="Please fill in the fields"
            )
            return

        def _send_email():
            """
            Call the Bash script with the video link, subject, and email address as arguments in a separate thread
            """
            try:
                command = ["bash", "mail.sh", self.video_link, subject, mail, text]
                is_mail_sent = subprocess.run(command, stdout=subprocess.PIPE)
                if is_mail_sent.returncode == 0:
                    messagebox.showinfo(
                        title="Message sent", message="Video link successfully sent"
                    )
                    self.on_mail_window_close()

            except (IndexError, subprocess.SubprocessError):
                messagebox.showerror("Error", "Failed to mail video")

        threading.Thread(target=_send_email).start()

    def on_mail_window_close(self):
        """Close the Toplevel window"""
        self.mail_window.destroy()
