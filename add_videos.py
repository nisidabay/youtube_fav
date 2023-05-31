# type: ignore
import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
import threading


class AddVideos:

    """
    A dialog box allowing users to add new videos to the database.

    This class creates a tkinter dialog box where users can input details for a
    new video to be added to the videos database. The required fields are title,
    link, channel, and category of the video. The 'category' field is populated
    with options from the 'categories_table' in the database. When the user
    clicks the "Add video" button, the inputted details are validated to ensure
    they are not empty. If valid, the new video is added to the 'videos_table'
    in the database and the main application's treeview is updated with the new
    video details. If any fields are empty, an error message is displayed and the
    new video is not added to the database.

    Attributes:
        master: The parent tkinter widget.
        dialog: The tkinter dialog box for inputting new video details.
        video_title: The tkinter StringVar storing the inputted video title.
        video_link: The tkinter StringVar storing the inputted video link.
        video_channel: The tkinter StringVar storing the inputted video channel.
        combo_var: The tkinter StringVar storing the selected video category.

    Methods:
        _add_video: Validates the inputted video details and adds the new video to the 'videos_table' in the
                    database if all details are valid.
    """

    def __init__(self, master):
        """
        self: instance variable
        master: main Application
        """
        self.master = master

        # --Toplevel
        self.dialog = tk.Toplevel(self.master)
        self.dialog.title("Add Video")
        self.dialog.geometry(self.master.center_window(550, 350))
        self.dialog.resizable(False, False)

        # --video_title Label
        self.video_title = ttk.Label(self.dialog, text="Title")
        self.video_title.pack(pady=5)

        # --video_title Entry
        self.video_title_var = tk.StringVar()
        self.video_title_entry = ttk.Entry(
            self.dialog, width=60, textvariable=self.video_title_var
        )
        self.video_title_entry.pack()

        # --video_link Label
        video_link = ttk.Label(self.dialog, text="Link")
        video_link.pack(pady=5)

        # --video_link Entry
        self.video_link_var = tk.StringVar()
        self.video_link_entry = ttk.Entry(
            self.dialog, width=60, textvariable=self.video_link_var
        )
        self.video_link_entry.pack()

        # --video_channel Label
        video_channel_label = ttk.Label(self.dialog, text="Channel")
        video_channel_label.pack(pady=5)

        # --video_channel Entry
        self.video_channel_var = tk.StringVar()
        self.video_channel_entry = ttk.Entry(
            self.dialog, width=30, textvariable=self.video_channel_var
        )
        self.video_channel_entry.pack()

        # --video_categories_label Label
        video_categories_label = ttk.Label(self.dialog, text="Category")
        video_categories_label.pack(pady=5)

        # --Combobox
        items = self.master.db._show_categories()
        self.combo_var = tk.StringVar(value=items[0])
        self.video_categories = ttk.Combobox(
            self.dialog, textvariable=self.combo_var, values=items
        )
        self.video_categories.pack(pady=5)

        add_button = ttk.Button(
            self.dialog,
            text="Add video",
            style="Accent.TButton",
            command=lambda: threading.Thread(target=self._add_video()).start,
        )
        add_button.pack(
            pady=10, padx=10, side=tk.LEFT, fill=tk.X, anchor=tk.CENTER, expand=True
        )

        close_button = ttk.Button(
            self.dialog,
            text="Close",
            style="Accent.TButton",
            command=self.dialog.destroy,
        )
        close_button.pack(
            padx=10, side=tk.LEFT, fill=tk.X, anchor=tk.CENTER, expand=True
        )

        self.video_title_entry.focus_set()

        # Wait until dialog is destroyed
        self.master.wait_window(self.dialog)

    def _add_video(self) -> None:
        """Validates the inputted video details and adds the new video to the
        'videos_table' in the database if all details are valid.
        """

        _validate_fields = [
            self.video_title_var.get(),
            self.video_link_var.get(),
            self.video_channel_var.get(),
            self.combo_var.get(),
        ]

        for validate in _validate_fields:
            if validate == "" or not instance(validate, str):
                messagebox.showerror(
                    title="Empty fields", message="Empty fields not allowed"
                )

                return

        # -- Query to insert videos
        self.query_insert_video = self.master.db.insert_video(
            self.video_title_var.get(),
            self.video_link_var.get(),
            self.video_channel_var.get(),
            self.combo_var.get(),
        )

        # -- Refresh the new video information in the Treeview
        self.master.read_data()

        # Close dialog
        self.dialog.destroy()
