import tkinter as tk
import ttkbootstrap as ttk
from tkinter import messagebox
from ttkbootstrap.tooltip import ToolTip


class RateVideo:
    """A dialog box allowing users to rate videos in the database."""

    def __init__(self, master, video_data: list) -> None:
        """
        Initialize the RateVideos dialog box.

        Args:
            master: The master create_widgets.py script.
                    It has some methods that we need.
            video_data (list): Data extracted from the Treeview.
        """
        self.master = master
        self.video_data = video_data
        self.video_id = self.video_data[0]["video_id"]

        # -- Create dialog
        self.ratevideos_dialog = tk.Toplevel(self.master)
        self.ratevideos_dialog.attributes("-topmost", True)
        self.ratevideos_dialog.title("Rate Video")
        self.ratevideos_dialog.geometry(self.master.center_window(550, 400))
        self.ratevideos_dialog.resizable(False, False)

        self.create_widgets()

    def create_widgets(self) -> None:
        """
        Create the widgets for the RateVideos dialog.

        Populate the widgets with the video_data extracted from the Treeview.
        """

        # -- video_title Label
        self.video_title_label = ttk.Label(self.ratevideos_dialog, text="Title")
        self.video_title_label.pack(pady=5)

        # -- video_title Entry
        self.video_title = tk.StringVar(value=self.video_data[0]["title"])

        self.video_title_entry = ttk.Entry(
            self.ratevideos_dialog,
            width=60,
            textvariable=self.video_title,
            state=tk.DISABLED,
        )
        self.video_title_entry.pack()
        self.video_title_entry.focus_set()

        # -- video_link Label
        video_link_label = ttk.Label(self.ratevideos_dialog, text="Link")
        video_link_label.pack(pady=5)

        # --video_link Entry
        self.video_link = tk.StringVar(value=self.video_data[0]["link"])

        self.video_link_entry = ttk.Entry(
            self.ratevideos_dialog,
            width=60,
            textvariable=self.video_link,
            state=tk.DISABLED,
        )
        self.video_link_entry.pack()

        # --video_channel_label
        video_channel_label = ttk.Label(self.ratevideos_dialog, text="Channel")
        video_channel_label.pack(pady=5)

        # --video_channel Entry
        self.video_channel = tk.StringVar(value=self.video_data[0]["channel"])

        self.video_channel_entry = ttk.Entry(
            self.ratevideos_dialog,
            width=30,
            textvariable=self.video_channel,
            state=tk.DISABLED,
        )
        self.video_channel_entry.pack()

        # --video_categories Label
        video_categories_label = ttk.Label(self.ratevideos_dialog, text="Category")
        video_categories_label.pack(pady=5)

        # --video_categories Combobox
        # --get the video category as a string
        self.category_var = tk.StringVar(value=str(self.video_data[0]["categories"][0]))

        # --store all the categories available
        categories = self.master.db._show_categories()
        self.cb_video_categories = ttk.Combobox(
            self.ratevideos_dialog,
            textvariable=self.category_var,
            values=categories,
            state=tk.DISABLED,
        )
        self.cb_video_categories.pack(pady=5)

        # -- Rating Label
        self.checkbutton_frame = ttk.LabelFrame(
            self.ratevideos_dialog, text="Add rating"
        )
        self.checkbutton_frame.pack(anchor=tk.CENTER, pady=15)

        # -- Variable to store rating value
        self.rating_var = tk.StringVar()
        self.rating_checkbuttons = []
        # -- Create five checkbuttons
        for i in range(5):
            self.checkbutton = ttk.Checkbutton(
                self.checkbutton_frame,
                text="*",
                variable=self.rating_var,
                onvalue="*" * (i + 1),
                offvalue="",
                # offvalue="-" * (i + 1),
            )
            self.checkbutton.pack(anchor=tk.W, side=tk.LEFT, pady=2, padx=5)
            self.rating_checkbuttons.append(self.checkbutton)

        # --add_button Button
        add_button = ttk.Button(
            self.ratevideos_dialog, text="Save changes", command=self.save_values
        )
        add_button.pack(
            pady=5, padx=10, side=tk.LEFT, fill=tk.X, anchor=tk.CENTER, expand=True
        )

        ToolTip(
            add_button,
            text="Save and close",
            bootstyle="danger",
        )

        # --close_button Button
        close_button = ttk.Button(
            self.ratevideos_dialog,
            text="Cancel",
            command=self.ratevideos_dialog.destroy,
        )
        close_button.pack(
            padx=5, side=tk.LEFT, fill=tk.X, anchor=tk.CENTER, expand=True
        )

        ToolTip(
            close_button,
            text="Cancel without saving",
            bootstyle="danger",
        )

        # Wait until dialog is destroyed
        self.master.wait_window(self.ratevideos_dialog)

    def save_values(self) -> None:
        """
        Save the rating for current video

        """
        self._update_values()

    def _update_values(self) -> None:
        """
        Update the values of the current video in the database.
        """

        current_rating = self.rating_var.get()

        # -- If the video already has a rating this is an update
        if self.master.db.get_rating_id_for_video(self.video_id):
            if update := self.master.db.update_rating_for_video(
                self.video_id, current_rating
            ):
                messagebox.showinfo(
                    title="Updated rating",
                    message=f"Updated rating for video\n\n{self.video_title.get()}",
                )
        # -- This is an update
        elif self.master.db.insert_rating_for_video(self.video_id, current_rating):
            messagebox.showinfo(
                title="Inserted rating",
                message=f"Inserted rating for video\n\n{self.video_title.get()}",
            )

        else:
            self.master.db.insert_rating_for_video(self.video_id, current_rating)
        # -- Refresh and display the new video in the Treeview
        self.master.update_data(query="all")

        # -- Close AddVideos dialog
        self.ratevideos_dialog.destroy()
