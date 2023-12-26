import tkinter as tk
from tkinter import messagebox

import ttkbootstrap as ttk
from ttkbootstrap.tooltip import ToolTip


class RateVideo:
    """Rate links in the database."""

    def __init__(self, master, link_data: list) -> None:
        """
        Initialize the RateVideos dialog box.

        Args:
            master: The master make_gui.py script.

            link_data (list): Data extracted from the Treeview.
        """
        self.master = master
        self.link_data: list[tuple] = link_data
        self.link_id = self.link_data[0]["video_id"]  # type:ignore

        # -- Create dialog
        self.ratelinks_dialog = tk.Toplevel(self.master)
        self.ratelinks_dialog.attributes("-topmost", True)
        self.ratelinks_dialog.title("Rate link")
        self.ratelinks_dialog.geometry(self.master.center_window(550, 225))
        self.ratelinks_dialog.resizable(False, False)

        self.create_widgets()

    def create_widgets(self) -> None:
        """
        Create the widgets for the RateVideos dialog.
        """

        top_frame = ttk.Frame(self.ratelinks_dialog)
        top_frame.pack(anchor=tk.CENTER, pady=15)

        # -- Title. Get the channel referencing the link to rate
        title_var = tk.StringVar(value=self.link_data[0]["channel"])
        title = ttk.Label(
            top_frame,
            textvariable=title_var,
            font=("Arial", 12),
        )
        title.pack(pady=5)

        self.link_title_var = tk.StringVar(
            value=self.link_data[0]["title"]  # type:ignore
        )

        link_title = ttk.Label(
            top_frame,
            width=60,
            textvariable=self.link_title_var,
            bootstyle="info",  # type:ignore
            font=("Arial", 12),
        )
        link_title.pack()

        # -- Rating Label
        checkbutton_frame = ttk.LabelFrame(self.ratelinks_dialog, text="Add rating")
        checkbutton_frame.pack(anchor=tk.CENTER, pady=15)
        ToolTip(
            checkbutton_frame,
            text="Leave unchecked to remove rating",
            bootstyle="danger",
        )

        # -- Variable to store rating value
        self.rating_var = tk.StringVar()
        rating_checkbuttons = []
        # -- Create five checkbuttons
        for i in range(5):
            checkbutton = ttk.Checkbutton(
                checkbutton_frame,
                text="*",
                variable=self.rating_var,
                onvalue="*" * (i + 1),
                offvalue="",
            )
            checkbutton.pack(anchor=tk.W, side=tk.LEFT, pady=2, padx=5)
            rating_checkbuttons.append(checkbutton)

        bottom_frame = ttk.Frame(self.ratelinks_dialog)
        bottom_frame.pack(fill=tk.X, anchor=tk.CENTER, pady=15)
        # --add_button Button
        add_button = ttk.Button(
            bottom_frame, text="Save changes", command=self.save_values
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
            bottom_frame,
            text="Cancel",
            command=self.ratelinks_dialog.destroy,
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
        self.master.wait_window(self.ratelinks_dialog)

    def save_values(self) -> None:
        """
        Save the rating for current link

        """
        self._update_values()

    def _update_values(self) -> None:
        """
        Update the values of the current link in the database.
        """

        current_rating: str = self.rating_var.get()

        # -- If the link already has a rating this is an update
        if self.master.db.get_rating_id_for_video(self.link_id):
            #  WARNING:  update is not used
            if update := self.master.db.update_rating_for_video(
                self.link_id, current_rating
            ):
                messagebox.showinfo(
                    title="Updated rating",
                    message=f"Updated rating for title\n\n{self.link_title_var.get()}",
                )
        # -- This is an update
        elif self.master.db.insert_rating_for_video(self.link_id, current_rating):
            messagebox.showinfo(
                title="Inserted rating",
                message=f"Inserted rating for title\n\n{self.link_title_var.get()}",
            )

        else:
            self.master.db.insert_rating_for_video(self.link_id, current_rating)
        # -- Refresh and display the new video in the Treeview
        self.master.update_data(query="all")

        # -- Close AddVideos dialog
        self.ratelinks_dialog.destroy()
