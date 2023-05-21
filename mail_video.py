import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
import threading
import subprocess


class MailVideo:
    def __init__(self, master, video_link: str):
        self.master = master
        self.video_link = video_link

        # -- Toplevel
        self.mail_window = tk.Toplevel(self.master)
        self.mail_window.transient()
        self.mail_window.title("Mail video")
        self.mail_window.geometry("500x185")
        self.mail_window.resizable(False, False)

        # -- Label
        ttk.Label(self.mail_window, text="Subject:").grid(
            row=0, column=0, padx=10, pady=5, sticky="w"
        )
        ttk.Label(self.mail_window, text="Email address:").grid(
            row=1, column=0, padx=10, pady=15, sticky="w"
        )

        # -- Entry
        self.subject_entry = ttk.Entry(self.mail_window, width=40)
        self.subject_entry.grid(row=0, column=1, columnspan=2, padx=10, pady=15)
        self.subject_entry.focus_set()

        self.email_entry = ttk.Entry(self.mail_window, width=40)
        self.email_entry.grid(row=1, column=1, columnspan=2, padx=10, pady=15)

        # -- Button
        ttk.Button(
            self.mail_window,
            text="Send",
            command=self.send_email,
        ).grid(row=2, column=1, padx=10, pady=5, sticky="w")

        ttk.Button(
            self.mail_window,
            text="Cancel",
            command=self.on_mail_window_close,
        ).grid(row=2, column=2, padx=10, pady=5, sticky="e")

        self.master.wait_window(self.mail_window)

    def send_email(self) -> None:
        """Send email with video link"""

        # Retrieve the subject and email address from the entries in the Toplevel window
        subject = self.subject_entry.get()
        mail = self.email_entry.get()

        if not subject or not mail:
            messagebox.showwarning(
                title="Missing data", message="Please fill in the fields"
            )
            return

        # -- Call the Bash script with the video link, subject, and email address as arguments in a separate thread
        def _send_email():
            """Run the bash script to mail the video"""
            try:
                command = ["bash", "mail.sh", self.video_link, subject, mail]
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
